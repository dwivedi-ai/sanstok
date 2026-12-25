"""Reading the dictionary: connections, and turning a row into an `Entry`."""

from __future__ import annotations

import json
import re
import sqlite3
import threading
from collections.abc import Iterable
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Any

from .. import paths
from ..contracts import Bi, Entry, Example, Frame, Near, NominalSpec, Sense, Source, VerbSpec, sa
from ..text import normalize
from . import keys

_local = threading.local()
_COLUMNS = "n, id, lemma, pos, pop, count, rank, level, body"
_WIKTIONARY = "https://en.wiktionary.org/wiki/"
_KNOWN = {"dcs", "wiktionary", "vaidya", "ashtadhyayi"}


def connection() -> sqlite3.Connection:
    """One read-only connection per thread. A rebuilt file is noticed and opened afresh."""
    path = paths.need("dictionary.db")
    stat = path.stat()
    current = (str(path), stat.st_ino, stat.st_mtime_ns)
    if getattr(_local, "stamp", None) != current:
        old = getattr(_local, "db", None)
        if old is not None:
            old.close()
        _local.db = _open(path)
        _local.stamp = current
        _local.vaidya = bool(_local.db.execute("SELECT 1 FROM sqlite_master WHERE name = 'vaidya_entry'").fetchone())
    return _local.db


def _open(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, check_same_thread=False)
    db.executescript("PRAGMA query_only=1; PRAGMA mmap_size=268435456; PRAGMA cache_size=-16000;")
    return db


def stamp() -> tuple[str, int, int]:
    """Identifies the opened file; caches use it as part of their key."""
    return _local.stamp


def has_vaidya() -> bool:
    connection()
    return _local.vaidya


def tables(name: str) -> tuple[str, ...]:
    """A table and, when the build has it, its Vaidya counterpart."""
    return (name, f"vaidya_{name}") if has_vaidya() else (name,)


# ---------------------------------------------------------------- rows to entries

def _example(e: dict[str, Any], src: str) -> Example:
    given = e.get("source")
    source = None
    if given:
        source = Source(id=str(given.get("id", "")), where=str(given.get("where", "")))
    elif not e.get("composed"):
        source = Source(id=src, where=e.get("where", ""))
    return Example(text=sa(e["sa"]), meaning=Bi(hi=e.get("hi", ""), en=e.get("en", "")), source=source, composed=bool(e.get("composed")))


def _bi(both: dict[str, str] | None) -> Bi | None:
    return Bi(hi=both.get("hi", ""), en=both.get("en", "")) if both else None


def _sense(entry_id: str, n: int, s: dict[str, Any]) -> Sense:
    src = s["src"]
    return Sense(id=s.get("id") or f"{entry_id}#{n}", en=s["en"], hi=s.get("hi", ""), hi_by=s.get("hi_by", ""), usage=s.get("usage", ""),
                 note=_bi(s.get("note")), case_note=_bi(s.get("case_note")), examples=[_example(e, src) for e in s.get("ex", ())], source=Source(id=src, where=s.get("where", "")),
                 reviewed=s.get("reviewed", False))


def _frames(entry_id: str, derived: str) -> list[Any]:
    try:
        from ..library import frame_sets
        return [one for one in frame_sets(entry_id, derived=derived) if one.basis != "unknown"]
    except Exception:                               # the library is not written or not complete yet: a word is still a word
        return []


def _place_frames(entry_id: str, derived: str, senses: list[Sense]) -> None:
    """A frame that belongs to one meaning goes to that sense; otherwise to the first."""
    from .merge import gloss_terms
    for one in _frames(entry_id, derived):
        home = senses[0]
        if one.sense is not None and len(senses) > 1:
            meant = gloss_terms(one.sense.en)
            home = next((s for s in senses if meant & gloss_terms(s.en)), home)
        frames: list[Frame] = home.frames
        frames.extend(f for f in one.frames if f not in frames)


def entry(row: tuple[Any, ...]) -> Entry:
    n, entry_id, lemma, pos, _, count, rank, level, raw = row
    body = json.loads(raw)
    listed = body["senses"]
    more: list[dict[str, Any]] = []
    if has_vaidya() and n < 10_000_000:
        if found := connection().execute("SELECT body FROM vaidya_sense WHERE n = ?", (n,)).fetchone():
            more = json.loads(found[0])
            listed = _with_vaidya(listed, more)
    highest = max((int(m[1]) for s in listed if (m := re.search(r"#(\d+)$", s.get("id", "")))), default=0)
    senses, k = [], highest
    for s in listed:
        if not s.get("id"):
            k += 1
        senses.append(_sense(entry_id, k, s))
    verb = body.get("verb")
    nominal = body.get("nominal")
    if nominal and "-" not in nominal["stem"] and (stem := next((s["stem"] for s in more if "stem" in s), "")):
        nominal["stem"] = stem
    if senses:
        _place_frames(entry_id, verb.get("derived", "") if verb else "", senses)
    false_friend = body.get("false_friend")
    return Entry(id=entry_id, lemma=sa(lemma), pos=pos, nominal=NominalSpec(**nominal) if nominal else None,
                 verb=VerbSpec(**verb) if verb else None, senses=senses, count=count, rank=rank, level=level,
                 false_friend=Bi(**false_friend) if false_friend else _false_friend(lemma),
                 synonyms=body.get("synonyms", []), related=body.get("related", []),
                 near=[Near(entry_id=one["id"], difference=_bi(one)) for one in body.get("near", ())], topics=body.get("topics", []), parts=body.get("parts", []))


def _with_vaidya(senses: list[dict[str, Any]], more: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Meanings that Vaidya adds come last; a quotation for a meaning we have goes to that meaning."""
    for s in more:
        if "at" in s:
            senses[s["at"]].setdefault("ex", []).extend(s["ex"])
    return senses + [s for s in more if "en" in s]


def _false_friend(lemma: str) -> Bi | None:
    try:
        from ..library import false_friend
        return false_friend(lemma)
    except Exception:
        return None


def by_numbers(numbers: Iterable[int]) -> dict[int, Entry]:
    out: dict[int, Entry] = {}
    db = connection()
    for n in numbers:
        table = "vaidya_entry" if n >= 10_000_000 else "entry"
        if row := db.execute(f"SELECT {_COLUMNS} FROM {table} WHERE n = ?", (n,)).fetchone():
            out[n] = entry(row)
    return out


PREFIX_SPELLINGS = {"ut": "ud", "nir": "nis", "niH": "nis", "dur": "dus", "duH": "dus", "saM": "sam", "Srad": "Srat"}


def verb_key(upadesha: str, gana: int, prefixes: Iterable[str], derived: str = "") -> str:
    """One key for one verb, however its prefixes are spelled."""
    return "|".join((upadesha, str(gana), "-".join(PREFIX_SPELLINGS.get(p, p) for p in prefixes), derived))


@lru_cache(maxsize=1)
def aliases() -> dict[str, str]:
    text = files(__package__).joinpath("aliases.tsv").read_text(encoding="utf-8")
    return {asked: ours for asked, ours, _ in (line.split("\t") for line in text.splitlines() if line and line[0] != "#")}


def kept_ids() -> dict[str, str]:
    """Number in the DCS word list -> the id that its word keeps."""
    text = files(__package__).joinpath("kept_ids.tsv").read_text(encoding="utf-8")
    return dict(line.split("\t")[:2] for line in text.splitlines() if line and line[0] != "#")


def _other_spellings(entry_id: str) -> list[str]:
    """ut-sTA.v1 and ud-sTA.v1 are the same word; so are kfp.v1 and kxp.v1, Sru.v5 and Sru.v1."""
    *prefixes, last = entry_id.split("-")
    options = [[p, PREFIX_SPELLINGS.get(p, p), *(k for k, v in PREFIX_SPELLINGS.items() if v == p)] for p in prefixes]
    lasts = [last, *([aliases()[last]] if last in aliases() else ()), last.replace("x", "f"), re.sub(r"kfp\b", "kxp", last)]
    ids = [""]
    for group in options:
        ids = [f"{i}{p}-" for i in ids for p in dict.fromkeys(group)]
    whole = [ours for i in ids if (ours := aliases().get(i + last))]
    return list(dict.fromkeys([*whole, *(i + x for i in ids for x in lasts)]))


def _row(entry_id: str) -> tuple[Any, ...] | None:
    db = connection()
    for candidate in [entry_id, *(_other_spellings(entry_id) if ".v" in entry_id else filter(None, [aliases().get(entry_id)]))]:
        for table in tables("entry"):
            if row := db.execute(f"SELECT {_COLUMNS} FROM {table} WHERE id = ?", (candidate,)).fetchone():
                return row
    return _by_shape(entry_id)


def _by_shape(entry_id: str) -> tuple[Any, ...] | None:
    """The same word spelled otherwise (ardDa, arDa), a name asked for as a noun, or a derived verb asked for by its stem (cikIrz)."""
    lemma, dot, kind = entry_id.partition(".")
    if not lemma or not dot or "-" in lemma or kind[-2:-1] == ".":
        return None
    pos = "v" if re.fullmatch(r"v\d+", kind) else kind
    allowed = ("n", "name") if pos in ("n", "name") else (pos,)
    for table in tables("entry"):
        rows = connection().execute(f"SELECT {_COLUMNS} FROM {table} WHERE fold = ? ORDER BY pop DESC", (keys.fold(lemma),)).fetchall()
        for row in rows:
            if row[3] in allowed and (pos != "v" or json.loads(row[8]).get("verb", {}).get("derived")):
                return row
    return None


def get(entry_id: str) -> Entry | None:
    """The entry with this id. Another spelling of the id leads to the same entry, which always carries its own id."""
    row = _row(normalize(entry_id))
    return entry(row) if row else None


def by_lemma(slp1: str, pos: str | None = None) -> list[Entry]:
    slp1 = normalize(slp1)
    db, fold = connection(), keys.fold(slp1)
    rows = [r for t in tables("entry") for r in db.execute(f"SELECT {_COLUMNS} FROM {t} WHERE fold = ?", (fold,))]
    if exact := [r for r in rows if r[2] == slp1]:
        rows = exact
    rows.sort(key=lambda r: (-r[4], r[1]))
    # As the sources spell it: sampUjay, prAh, atIsAra. AhvA is a noun here, and also what the corpus list calls the verb Ahve.
    columns, known = ", ".join(f"entry.{c.strip()}" for c in _COLUMNS.split(",")), {r[1] for r in rows}
    more = db.execute(f"SELECT {columns} FROM spelled JOIN entry USING(n) WHERE spelled.fold = ? ORDER BY pop DESC", (fold,))
    rows += [r for r in more if r[1] not in known and (not known or r[3] == "v")]
    return [entry(r) for r in rows if pos is None or r[3] == pos]


def common(level: int | None = None, limit: int = 100, *, topic: str | None = None) -> list[Entry]:
    """The commonest words, of one level or one topic if asked."""
    where, args = ["1"], []
    if level is not None:
        where.append("level = ?")
        args.append(level)
    if topic is not None:
        where.append("n IN (SELECT n FROM topic WHERE topic = ?)")
        args.append(topic)
    rows = connection().execute(f"SELECT {_COLUMNS} FROM entry WHERE {' AND '.join(where)} ORDER BY pop DESC, n LIMIT ?", (*args, limit)).fetchall()
    return [entry(r) for r in rows]


def topics() -> dict[str, int]:
    """Topics of our own words, with the number of words in each, the largest first."""
    return dict(connection().execute("SELECT topic, count(*) c FROM topic GROUP BY topic ORDER BY c DESC, topic").fetchall())

"""Builds data/dictionary.db from the downloaded sources and our own words. Safe to repeat; the finished file is swapped in at the end."""

from __future__ import annotations

import gc
import hashlib
import json
import os
import re
import sqlite3
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from datetime import date
from importlib.resources import files
from pathlib import Path
from typing import Any

from .. import paths
from ..contracts import NominalSpec
from ..text import normalize
from . import enrich, genders, keys, merge, spec, terms, usage
from .merge import Word
from .records import RawSense, Row
from .prefixes import join
from .sources import dcs, dhatu, glosses, meanings, names, vaidya, wiktionary
from .store import aliases, kept_ids, verb_key
from .verbs import Roots

Progress = Callable[[str], None]
FORMAT = 2                                          # raise when the tables change
VAIDYA_FROM = 10_000_000                            # row numbers of words that only Vaidya has
MISSING_HINDI = "dictionary_missing_hindi.tsv"


def database() -> Path:
    return paths.data_dir() / "dictionary.db"


def _sources() -> Path:
    return paths.data_dir() / "sources"


# ---------------------------------------------------------------- reading and merging

def _preferred_listings(roots: Roots) -> dict[str, int]:
    """Among same-looking roots, the order the form engine uses."""
    try:
        from ..forms import analyse_verb_root
    except ImportError:
        return {}
    order: dict[str, int] = {}
    for name in {one.root for one in roots.listings}:
        for i, found in enumerate(analyse_verb_root(name)):
            order.setdefault(found.upadesha, i)
    return order


class Material:
    """Everything read from disk and merged into words."""

    def __init__(self, say: Progress):
        src = _sources()
        say("reading our own words")
        core = list(glosses.rows(paths.content_dir() / "glosses"))
        say("reading the corpus word list")
        self.tagged = dcs.concepts(src / "dcs-lookup" / "sembank-attestations.xml")
        listed = list(dcs.rows(src / "dcs-lookup", self.tagged))
        say("reading Wiktionary and the root list")
        wikt = list(wiktionary.rows(src / "wiktionary" / "sanskrit.jsonl.gz"))
        root_rows = list(dhatu.rows(src / "ashtadhyayi" / "data.txt"))
        self.roots = Roots(root_rows, paths.need("vidyut/prakriya/dhatupatha.tsv"))
        english = merge.english_words([*listed, *wikt])
        self.scraps = 0
        for r in (*listed, *wikt):
            kept = [s for s in r.senses if not merge.is_scrap(s.en, english)]
            self.scraps += len(r.senses) - len(kept)
            r.senses = kept
        self.rows_read = {"glosses": len(core), "dcs": len(listed), "wiktionary": len(wikt), "ashtadhyayi": len(root_rows)}
        for r in core:
            if r.verb:
                self.roots.core[r.verb.root.replace("x", "f"), r.verb.gana].add(r.upadesha)
                if not r.verb.prefixes and r.klass:
                    self.roots.known.setdefault(re.sub(r"a?t[ie]$", "", r.klass), r.verb)
        self.roots.known = {k: v for k, v in self.roots.known.items() if k.endswith("ay")}

        say("merging nouns, adjectives and particles")
        pos_of: dict[str, set[str]] = defaultdict(set)
        for r in core:
            pos_of[r.lemma].add(r.pos)
        words = merge.nominals([r for r in core + listed + wikt if r.pos != "v"], pos_of)
        say("finding the roots of verbs")
        found, unresolved = merge.verbs([r for r in core if r.pos == "v"], [r for r in listed if r.pos == "v"],
                                        [r for r in wikt if r.pos == "v"], root_rows, self.roots, _preferred_listings(self.roots))
        words += found
        join.cache_clear()                                      # 200 MB of spellings that nothing needs any more
        self.why: dict[int, str] = {}
        for row, why in unresolved:
            if row.src == "dcs" and row.senses:
                w = Word(row.lemma, "v")
                w.add(row)
                words.append(w)
                self.why[id(w)] = why
        for w in words:
            merge.order_senses(w)
        self.without_meaning = sum(1 for w in words if not w.senses)
        words = [w for w in words if w.senses]
        for w in words:
            if merge.is_name(w):
                w.pos = "name"
        merge.settle_genders(words)
        self.genders = genders.order(words, genders.together(src / "vaidya" / "lrv.txt"))
        merge.give_ids(words, aliases(), kept_ids())                     # an old id never comes to mean another word
        self.words = words
        self.meanings = _add_meanings(words, paths.content_dir() / "meanings")
        if self.meanings["lines"]:
            say(f"our own meanings: {self.meanings['used']} of {self.meanings['lines']} lines used; the others are listed in dictionary.BUILD.json")


def _add_meanings(words: list[Word], folder: Path) -> dict[str, Any]:
    """Put the lines of content/meanings first in their entries. The ids are settled by now, so no line can change one."""
    by_id = {w.id: w for w in words}
    files: set[str] = set()
    not_used: list[dict[str, Any]] = []
    said: list[dict[str, Any]] = []
    chosen: dict[str, list[RawSense]] = defaultdict(list)
    written_for: dict[str, str] = {}                               # sense -> the id in its line, which may be an old one
    read, version = 0, meanings.digest(folder)
    for line in meanings.lines(folder):
        read += 1
        files.add(line.file)
        moved = aliases().get(f"{line.id}|{line.sense.en}") if line.sense else None         # one half of an entry that was split
        w = by_id.get(moved or line.id) or by_id.get(aliases().get(line.id, ""))
        if line.sense is None:
            not_used.append(line.report())
        elif w is None:
            not_used.append(line.report("no entry has this id"))
        elif same := merge.says_the_same(line.sense, [*w.own, *(s for s in chosen[w.id] if written_for[s.id] != line.id)]):
            said.append(line.report(f"{same.id} says the same"))
        else:
            line.sense.id = f"{w.id}#{len(w.own) + len(chosen[w.id]) + 1}"
            written_for[line.sense.id] = line.id
            chosen[w.id].append(line.sense)
    chosen = {i: senses for i, senses in chosen.items() if senses}
    for i, senses in chosen.items():
        by_id[i].given = senses
        merge.order_senses(by_id[i])
    return {"files": len(files), "lines": read, "used": read - len(not_used) - len(said), "words": len(chosen), "digest": version,
            "said_already": said, "not_used": not_used}


def _attach_vaidya(material: Material, index: enrich.Index, path: Path, ours: set[str]) -> tuple[dict[str, list[dict[str, Any]]], list[Word]]:
    """Senses of Vaidya for words we have, and words that only Vaidya has. Nothing here touches the other words.
    `ours`: ids that only our list of names has; preraRA "urging on" is not the name Prerna."""
    extra: dict[str, list[RawSense]] = defaultdict(list)
    groups: dict[tuple[str, str], list[Word]] = defaultdict(list)
    respelled: dict[tuple[str, str], list[Word]] = defaultdict(list)                        # atIsAra: here an entry atisAra
    verbs = {merge._root_key(w.verb): w for w in reversed(material.words) if w.verb}
    for w in material.words:
        if w.pos != "v" and w.id not in ours:
            family = "n" if w.pos == "name" else w.pos
            groups[family, keys.fold(w.lemma)].append(w)
            for r in w.rows:
                if r.spelled and keys.fold(r.spelled) != keys.fold(w.lemma):
                    respelled[family, keys.fold(r.spelled)].append(w)
    alone: list[Row] = []
    joints: dict[str, str] = {}
    for row in vaidya.rows(path):
        if row.verb:
            home = verbs.get(merge._root_key(row.verb))
        else:
            merge.normalise(row)
            place = row.family, keys.fold(row.lemma)
            home = merge._match(row, groups.get(place) or respelled.get(place) or [])
            if home is None and not groups.get(place):
                alone.append(row)
                continue
        if home is not None:
            extra[home.id] += row.senses
            if stem := spec.jointed(home.lemma, row.parts):
                joints.setdefault(home.id, stem)
    new = merge.nominals(alone, {})
    for w in new:
        merge.order_senses(w)
        w.senses = [s for r in w.rows for s in r.senses]
        if merge.is_name(w):
            w.pos = "name"
    merge.settle_genders(new)
    merge.give_ids(new, {*index.by_id, *aliases(), *kept_ids().values()})
    news = {i: _news(senses, index.by_id[i].senses) for i, senses in extra.items()}
    for i, stem in joints.items():
        news[i].append({"stem": stem})
    return {i: found for i, found in news.items() if found}, new


def _news(senses: list[RawSense], have: list[RawSense]) -> list[dict[str, Any]]:
    """What Vaidya adds to a word. Where it only repeats a meaning, its quotation goes to the sense at that place."""
    covered = set().union(*(merge.gloss_terms(s.en) for s in have))
    out = []
    for s in senses:
        ours = merge.repeats(s, have)
        if ours is None and not s.examples and "(" not in s.en and merge.gloss_terms(s.en) <= covered:
            continue
        if ours is None:
            out.append(_sense_dict(s))
        elif s.examples:
            quoted = [e if e.get("composed") else {**e, "source": {"id": vaidya.ID, "where": e.get("where") or s.where}} for e in s.examples]
            out.append({"at": have.index(ours), "ex": quoted})
    return out


def _let_go(material: Material) -> None:
    """The words are written; Vaidya needs only their spellings and meanings, not the source rows."""
    material.tagged = {}
    del material.roots
    for w in material.words:
        w.rows, w.listing = [r for r in w.rows if r.spelled], None


# ---------------------------------------------------------------- writing

def _sense_dict(s: RawSense) -> dict[str, Any]:
    out: dict[str, Any] = {"en": s.en, "src": s.src}
    for key, value in (("id", s.id), ("hi", s.hi), ("hi_by", s.hi_by if s.hi else ""), ("usage", s.usage), ("where", s.where),
                       ("ex", list(s.examples)), ("note", s.note), ("case_note", s.case_note), ("reviewed", s.reviewed)):
        if value:
            out[key] = value
    return out


def _dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


class Writer:
    def __init__(self, path: Path):
        path.unlink(missing_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-20000;")
        self.db.executescript(files(__package__).joinpath("schema.sql").read_text(encoding="utf-8"))
        self.lacking: Counter[tuple[str, str]] = Counter()

    def entry(self, table: str, n: int, w: Word, pop: float, count: int, rank: int | None, level: int | None, body: dict[str, Any]) -> None:
        self.db.execute(f"INSERT INTO {table} VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                        (n, w.id, w.lemma, keys.fold(w.lemma), keys.skeleton(w.lemma), w.pos, pop, count, rank, level, _dump(body)))

    def body(self, n: int, w: Word, why: str = "") -> dict[str, Any]:
        out: dict[str, Any] = {"senses": [_sense_dict(s) for s in w.senses]}
        if w.pos == "v":
            made, reason = spec.verb(w, why)
        elif w.pos in ("ind", "prefix"):
            return out
        else:
            made, reason = spec.nominal(w)
        if made is None:
            self.lacking[w.pos, reason] += 1
        else:
            out["verb" if w.pos == "v" else "nominal"] = made
            if w.pos == "v":
                key = verb_key(made["upadesha"], made["gana"], made["prefixes"], made.get("derived", ""))
                self.db.execute("INSERT OR IGNORE INTO verb_key SELECT ?, ?", (key, n))
        return out

    def close(self) -> None:
        self.db.executescript(files(__package__).joinpath("indexes.sql").read_text(encoding="utf-8"))
        self.db.executescript("ANALYZE; ")
        self.db.commit()
        self.db.close()


def _write_words(out: Writer, material: Material, numbers: dict[str, int], count: dict[str, int], links: dict[str, list[tuple[str, float]]],
                 joined: dict[str, dict[str, list[str]]], say: Progress) -> dict[str, float]:
    rank = usage.ranks(count, {w.id: w.core.level for w in material.words if w.core and w.core.level})
    best = terms.strongest(material.tagged)
    pops: dict[str, float] = {}
    for w in material.words:
        n, core, seen = numbers[w.id], w.core, count.get(w.id, 0)
        level = core.level if core and core.level else usage.level_of(rank.get(w.id))
        pop = pops[w.id] = usage.popularity(core.level or 3 if core else None, seen)
        body = out.body(n, w, material.why.get(id(w), ""))
        if core:
            body |= {key: value for key, value in (("false_friend", core.false_friend), ("topics", core.topics)) if value}
            if near := [one for one in core.near if one["id"] in numbers]:
                body["near"] = near
            out.db.executemany("INSERT INTO topic VALUES(?,?)", [(topic, n) for topic in core.topics])
        for key, table in joined.items():
            if found := table.get(w.id):
                body[key] = found
        out.entry("entry", n, w, pop, seen, rank.get(w.id), level, body)
        others = {normalize(s) for r in w.rows if r.src in ("dcs", "glosses") for s in (r.lemma, r.spelled) if s} - {w.lemma}
        out.db.executemany("INSERT OR IGNORE INTO spelled VALUES(?,?,?)",
                           [(keys.fold(s), keys.skeleton(s), n) for s in sorted(others) if keys.fold(s) != keys.fold(w.lemma)])
        concepts = [c for r in w.rows if r.src == "dcs" for c in material.tagged.get(r.ref, [])]
        table = terms.english(w, concepts, best, links.get(w.id, ()))
        out.db.executemany("INSERT INTO term_en VALUES(?,?,?)", [(t, terms.score(r, pop), n) for t, r in table.items()])
        in_hindi = terms.hindi(w.senses, w.hindi)
        out.db.executemany("INSERT INTO term_hi VALUES(?,?,?,?)",
                           [(t, _hindi_skeleton(t), terms.score(r, pop), n) for t, r in in_hindi.items()])
        out.db.execute("INSERT INTO text_en(rowid, gloss) VALUES(?,?)", (n, "; ".join(s.en for s in w.senses)))
        if in_hindi:
            out.db.execute("INSERT INTO text_hi(rowid, gloss) VALUES(?,?)", (n, "; ".join(in_hindi)))
    say(f"wrote {len(material.words)} entries")
    return pops


def _hindi_skeleton(term: str) -> str:
    return " ".join(keys.skeleton(wiktionary.slp1(w)) for w in term.split())


def _write_vaidya(out: Writer, extra: dict[str, list[dict[str, Any]]], new: list[Word], numbers: dict[str, int], pops: dict[str, float],
                  left_over: Callable[[Word], int]) -> None:
    out.db.executescript("""
        CREATE TABLE vaidya_sense(n INTEGER PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE vaidya_entry AS SELECT * FROM entry WHERE 0;
        CREATE TABLE vaidya_term_en(term TEXT NOT NULL, score REAL NOT NULL, n INTEGER NOT NULL);
        CREATE VIRTUAL TABLE vaidya_text_en USING fts5(gloss, content='', tokenize="porter unicode61");""")
    for i, senses in extra.items():
        out.db.execute("INSERT INTO vaidya_sense VALUES(?,?)", (numbers[i], _dump(senses)))
        _write_vaidya_terms(out, numbers[i], [RawSense(s["en"], src=vaidya.ID) for s in senses if "en" in s], pops[i])
    for n, w in enumerate(new, VAIDYA_FROM):
        seen = left_over(w)
        out.entry("vaidya_entry", n, w, usage.popularity(None, seen), seen, None, None, out.body(n, w))
        _write_vaidya_terms(out, n, w.senses, 0.0)
    out.db.executescript("""
        CREATE UNIQUE INDEX vaidya_entry_n ON vaidya_entry(n);
        CREATE UNIQUE INDEX vaidya_entry_id ON vaidya_entry(id);
        CREATE INDEX vaidya_entry_fold ON vaidya_entry(fold, pop DESC);
        CREATE INDEX vaidya_entry_skel ON vaidya_entry(skel, pop DESC);
        CREATE INDEX vaidya_term ON vaidya_term_en(term, score DESC, n);""")


def _write_vaidya_terms(out: Writer, n: int, senses: list[RawSense], pop: float) -> None:
    word = Word("", "", senses=senses)
    out.db.executemany("INSERT INTO vaidya_term_en VALUES(?,?,?)",
                       [(t, terms.score(r, pop), n) for t, r in terms.english(word, [], {}).items()])
    out.db.execute("INSERT INTO vaidya_text_en(rowid, gloss) VALUES(?,?)", (n, "; ".join(s.en for s in senses)))


def _write_bridge(out: Writer, hindi: dict[str, list[str]]) -> None:
    """Hindi word -> English word, used only to search when nobody has written the Hindi meaning yet."""
    rows = []
    for word, english in hindi.items():
        term = keys.hindi(word)
        rows += [(term, _hindi_skeleton(term), e, round(0.8 * 0.85 ** i, 3)) for i, e in enumerate(english)]
    out.db.executemany("INSERT INTO bridge VALUES(?,?,?,?)", rows)


def _write_slips(out: Writer) -> None:
    """Keys that let a word be found with one letter wrong. Only for words people are likely to look for."""
    rows: set[tuple[str, str, str, float]] = set()
    for skel, pop in out.db.execute("SELECT skel, max(pop) p FROM entry GROUP BY skel HAVING p > 0.12 AND length(skel) > 3"):
        rows.update((k, "sa", skel, pop) for k in keys.deletes(skel))
    for term, best in out.db.execute("SELECT term, max(score) s FROM term_en WHERE term NOT LIKE '% %' GROUP BY term HAVING s > 0.25 AND length(term) > 3"):
        rows.update((k, "en", term, best) for k in keys.deletes(term))
    for skel, best in out.db.execute("SELECT skel, max(score) s FROM term_hi WHERE term NOT LIKE '% %' GROUP BY skel HAVING s > 0.3 AND length(skel) > 3"):
        rows.update((k, "hi", skel, best) for k in keys.deletes(skel))
    out.db.executemany("INSERT INTO slip VALUES(?,?,?,?)", sorted(rows))


def _missing_hindi(words: Iterable[Word], count: dict[str, int], path: Path) -> dict[str, dict[str, int]]:
    """The list of words that still need a Hindi meaning, the commonest first; and how many of the commonest have one."""
    rank = usage.ranks(count)
    ordered = sorted((w for w in words if w.id in rank), key=lambda w: rank[w.id])
    with path.open("w", encoding="utf-8") as f:
        f.write("rank\tid\tlemma\tenglish\n")
        for w in ordered:
            if not any(s.hi for s in w.senses):
                f.write(f"{rank[w.id]}\t{w.id}\t{w.lemma}\t{'; '.join(s.en for s in w.senses[:4])}\n")
    return {str(top): {"any": sum(1 for w in ordered[:top] if any(s.hi for s in w.senses)),
                       "first_sense": sum(1 for w in ordered[:top] if w.senses[0].hi)} for top in (500, 1000, 2000, 5000)}


def _drop_impossible_tables(out: Writer, table: str) -> None:
    """Grammarians' labels (liN) and bare consonants cannot be declined. Only odd endings can fail, so only those are tried."""
    try:
        from ..forms import decline
    except ImportError:
        return
    rows = out.db.execute(f"""SELECT n, pos, json_extract(body, '$.nominal') made FROM {table} WHERE made IS NOT NULL
        AND (substr(lemma, -1) NOT IN ('a','A','i','I','u','U','f','n','t','s','d') OR length(lemma) < 3)""").fetchall()
    for n, pos, made in rows:
        try:
            has = any(cell.forms for t in decline(NominalSpec(**json.loads(made))) for row in t.cells for cell in row)
        except ValueError:
            has = False
        if not has:
            out.db.execute(f"UPDATE {table} SET body = json_remove(body, '$.nominal') WHERE n = ?", (n,))
            out.lacking[pos, "no table for such a stem"] += 1


def build(progress: Progress | None = None, *, with_vaidya: bool = True, with_forms: bool = True) -> dict[str, Any]:
    """Make the database. `with_vaidya=False` leaves out everything that is under the GPL."""
    say: Progress = progress or (lambda _: None)
    from ..text import deva
    material = Material(say)
    say("counting use in the corpus")
    count, counted_by, left_over = usage.counts(material.words)
    index = enrich.Index(material.words, count)
    folder = _sources() / "wiktionary"
    boxes = list(wiktionary.boxes(folder / "english-translations.jsonl.gz"))
    given, modern, links = enrich.hindi_from_boxes(boxes, index)
    del boxes
    merge.give_ids(modern, {*index.by_id, *aliases(), *kept_ids().values()})
    named = enrich.names(names.rows(paths.content_dir() / "names"), index, modern)
    merge.give_ids(named, {*index.by_id, *aliases(), *kept_ids().values(), *(w.id for w in modern)})
    for w in (*modern, *named):
        material.words.append(w)
        index.add(w)
    hindi = wiktionary.hindi_words(folder / "hindi.jsonl.gz")
    placed = enrich.place_hindi(material.words, hindi)
    given_same = enrich.hindi_same_word(material.words, hindi, deva)
    say("linking synonyms, relatives and members of compounds")
    joined = {"synonyms": enrich.synonyms(material.words, material.tagged, index), "related": enrich.relatives(material.words, index),
              "parts": enrich.parts(material.words, index)}
    by_entry: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for (term, i), value in links.items():
        by_entry[i].append((term, value))

    final, part = database(), database().with_suffix(".db.part")
    final.parent.mkdir(parents=True, exist_ok=True)
    out = Writer(part)
    ordered = sorted(material.words, key=lambda w: (-count.get(w.id, 0), w.id))
    numbers = {w.id: n for n, w in enumerate(ordered, 1)}
    material.words = ordered
    say("writing entries and search tables")
    pops = _write_words(out, material, numbers, count, by_entry, joined, say)
    _write_bridge(out, hindi)
    _write_slips(out)
    coverage = _missing_hindi(ordered, count, paths.data_dir() / MISSING_HINDI)
    report: dict[str, Any] = {
        "format": FORMAT, "date": date.today().isoformat(), "entries": len(ordered), "counted_by": counted_by, "rows_read": material.rows_read,
        "by_pos": dict(Counter(w.pos for w in ordered)), "by_source": dict(Counter(s for w in ordered for s in {r.src for r in w.rows})),
        "rows_without_meaning": material.without_meaning, "scraps_dropped": material.scraps, "meanings": material.meanings, "hindi_from_translations": given, "hindi_same_word": given_same, "hindi_of_prefix_verbs": placed,
        "modern_from_translations": len(modern), "names": len(named), "genders": material.genders, "hindi_coverage": coverage,
    }
    _let_go(material)
    if with_vaidya:
        say("adding Vaidya in tables of its own")
        extra, new = _attach_vaidya(material, index, _sources() / "vaidya" / "lrv.txt", {w.id for w in named})
        _write_vaidya(out, extra, new, numbers, pops, left_over)
        report["vaidya"] = {"entries_with_senses": len(extra), "own_entries": len(new)}
        del extra, new
    known = set(numbers)
    report["links_to_unknown_words"] = sorted({i for w in ordered if w.core for i in (*w.core.synonyms, *w.core.related) if i not in known})
    del material, index, joined, by_entry, ordered
    gc.collect()
    for table in ("entry", "vaidya_entry") if with_vaidya else ("entry",):
        _drop_impossible_tables(out, table)
    report["without_spec"] = {f"{pos}: {why}": n for (pos, why), n in out.lacking.most_common()}
    if with_forms:
        from . import formindex
        report["forms"] = formindex.fill(out.db, say)
    out.db.executemany("INSERT INTO meta VALUES(?,?)", [("format", str(FORMAT)), ("report", _dump(report))])
    say("indexing")
    out.close()
    os.replace(part, final)
    _write_build_json(final, report)
    say("done")
    return report


def _write_build_json(path: Path, report: dict[str, Any]) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            digest.update(chunk)
    path.with_name("dictionary.BUILD.json").write_text(json.dumps({**report, "bytes": path.stat().st_size, "sha256": digest.hexdigest()},
                                                                  ensure_ascii=False, indent=1), encoding="utf-8")

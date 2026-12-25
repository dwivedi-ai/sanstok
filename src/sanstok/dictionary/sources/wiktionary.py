"""English Wiktionary, as extracted by wiktextract: Sanskrit entries, Hindi entries, and translation tables.

Only words written in Devanagari are read. Vedic senses are kept but marked; inflected forms are not taken
from here at all, because our own engine makes them.
"""

from __future__ import annotations

import gzip
import json
import re
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vidyut.lipi import Scheme, transliterate

from .. import keys
from ..prefixes import canonical, split_group
from ..records import RawSense, Row, VerbKey
from . import left_out

ID = "wiktionary"
URL = "https://en.wiktionary.org/wiki/"
_POS = {"noun": "n", "name": "name", "adj": "adj", "pron": "pron", "num": "num", "verb": "v", "root": "v", "adv": "ind", "particle": "ind",
        "conj": "ind", "intj": "ind", "prep": "ind", "postp": "ind", "ambiposition": "ind", "det": "pron", "article": "pron"}
_DEVANAGARI = re.compile(r"[\u0900-\u097F]+")
_ACCENTS = re.compile(r"[\u0951-\u0954\u1CD0-\u1CFF\uA8E0-\uA8F1]")
_NOT_A_WORD = {"form-of", "alt-of", "no-gloss", "character", "letter", "romanization"}
_VEDIC = {"Vedic", "Rigvedic", "obsolete"}
_MODERN = {"New-Sanskrit", "neologism", "modern"}
_DERIVED = {"causative", "desiderative", "intensive", "passive"}


def read(path: Path) -> Iterator[dict[str, Any]]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def slp1(deva: str) -> str:
    s = transliterate(_ACCENTS.sub("", deva).strip(" -"), Scheme.Devanagari, Scheme.Slp1)
    return s if re.fullmatch(r"[A-Za-z']+", s) else ""


def _plain_iast(accented: str) -> str:
    """'mahatī́' -> SLP1 'mahatI'. Accent marks go, length and dots stay, and so does the stroke of ś, which is no accent."""
    s = unicodedata.normalize("NFD", accented.split(",")[0].strip("*- "))
    s = unicodedata.normalize("NFC", re.sub("(?<![sS])\u0301|[\u0300\u0310]", "", s))
    out = transliterate(s, Scheme.Iast, Scheme.Slp1)
    return out if re.fullmatch(r"[A-Za-z]+", out) else ""


def _genders(d: dict[str, Any]) -> tuple[tuple[str, ...], int | None]:
    found, only = [], None
    for head in d.get("head_templates", []):
        args = head.get("args", {})
        for key in ("1", "2", "3", "g", "g2", "g3"):
            value = str(args.get(key, ""))
            if m := re.fullmatch(r"([mfn])(?:-(s|d|p))?", value):
                found.append(m[1])
                only = {"s": 1, "d": 2, "p": 3}.get(m[2] or "") or only
    return tuple(dict.fromkeys(found)), only


def _feminine(d: dict[str, Any], stem: str) -> str:
    for t in d.get("inflection_templates", []):
        if t["name"].startswith("sa-decl-adj"):
            fem = _plain_iast(str(t.get("args", {}).get("2", "")))
            if fem[-1:] in ("A", "I", "U", "i", "u") and fem != stem and fem[:1] == stem[:1]:
                return fem
    return ""


def _verb(d: dict[str, Any], lemma: str) -> tuple[VerbKey | None, tuple[str, ...]]:
    """A finite verb names its root and class; a bare root entry does not name its class (gana 0 = to be found)."""
    prefixes: list[str] = []
    for t in d.get("etymology_templates", []):
        if t["name"] in ("af", "affix", "prefix", "pre"):
            parts = [str(v) for k, v in sorted(t.get("args", {}).items()) if k.isdigit() and k != "1"]
            for part in parts[:-1]:
                prefixes += split_group(slp1(part)) or ()
            break
    if d["pos"] == "root":
        return VerbKey(lemma, 0, tuple(map(canonical, prefixes))), ()
    for head in d.get("head_templates", []):
        if head["name"] == "sa-verb":
            args = head.get("args", {})
            root, gana = slp1(str(args.get("1", ""))), str(args.get("2", ""))
            pada = str(args.get("3", ""))
            if root and gana.isdigit() and str(args.get("4", "present")) in ("present", "", "pres"):
                padas = tuple(p for p in ("P", "A") if p in pada.upper() or pada.upper() == "U")
                return VerbKey(root, int(gana), tuple(map(canonical, prefixes))), padas
    return None, ()


def _examples(sense: dict[str, Any]) -> tuple[dict[str, Any], ...]:
    out = []
    for e in sense.get("examples", []):
        text, meaning = _ACCENTS.sub("", e.get("text", "")), e.get("translation") or e.get("english") or ""
        ref = e.get("ref", "")
        if not meaning or not 8 <= len(text) <= 160 or len(meaning) > 260 or re.search(r"[Vv]eda|saṃhitā|Brāhmaṇa|BCE", ref):
            continue
        sa = transliterate(re.sub(r"[।॥\d०-९]+", " ", text), Scheme.Devanagari, Scheme.Slp1)
        sa = re.sub(r"\s+", " ", re.sub(r"[^A-Za-z' ]", " ", sa)).strip()
        if len(sa) >= 6:
            out.append({"sa": sa, "en": meaning, "where": re.sub(r"\s+", " ", ref)[:120], "composed": e.get("type") == "example"})
    return tuple(out[:2])


_FORM_OF = re.compile(r"script form of|^(?:Alternative|Obsolete) |^(?:nominative|vocative|accusative|instrumental|dative|ablative|genitive|locative)\b.* of ")


def _senses(d: dict[str, Any]) -> list[RawSense]:
    entry_vedic = any(h["name"] == "tlb" and "Vedic" in h.get("args", {}).values() for h in d.get("head_templates", []))
    out, seen, simple = [], set(), False
    for sense in d.get("senses", []):
        tags = set(sense.get("tags", []))
        if not tags & _DERIVED:
            simple = True
        elif simple and d.get("pos") == "verb":                     # "to fall", then its causative "to cut off (a head)" to the end of the page
            break
        if tags & _NOT_A_WORD or not sense.get("glosses"):
            continue
        en = re.sub(r"\s+", " ", sense["glosses"][-1]).strip(" .;:")
        en = re.sub(r"\s*\((?:[A-Z][\w.āīūṛṃḥṣśṇ]*[,;&. ]*)+c?\.?\)", "", en)                 # (MBh., Kāv. &c)
        if not en or en in seen or len(en) > 400 or _FORM_OF.search(en):
            continue
        seen.add(en)
        usage = "vedic" if entry_vedic or tags & _VEDIC else "modern" if tags & _MODERN else ""
        out.append(RawSense(en, usage=usage, src=ID, examples=_examples(sense)))
    return out


def rows(path: Path) -> Iterator[Row]:
    for n, d in enumerate(read(path)):
        pos, word = _POS.get(d.get("pos", "")), d.get("word", "")
        if not pos or not _DEVANAGARI.fullmatch(word):
            continue
        lemma, senses = slp1(word), [s for s in _senses(d) if left_out.right([s.en], ID, word)]
        if not lemma or not senses:
            continue
        row = Row(ID, word, lemma, pos, senses)
        row.synonyms = tuple(filter(None, (slp1(s.get("word", "")) for s in _all(d, "synonyms"))))
        if pos == "v":
            row.verb, row.padas = _verb(d, lemma)
            if row.verb is None:
                continue
        else:
            row.genders, row.only_number = _genders(d)
            if pos in ("adj", "pron", "num"):
                row.feminine, row.genders = _feminine(d, lemma), ("m", "f", "n")
        for t in d.get("etymology_templates", []):
            args = t.get("args", {})
            if t["name"] in ("compound", "com", "af", "affix") and args.get("1") == "sa" and pos != "v":
                members = [slp1(str(args.get(str(i), ""))) for i in range(2, 7) if args.get(str(i))]
                if len(members) > 1 and all(members) and not any(str(args.get(str(i), "")).startswith("-") for i in range(2, 7)):
                    row.parts = tuple(members)
                    break
        for c in d.get("categories", []) + [c for s in d.get("senses", []) for c in s.get("categories", [])]:
            name = c["name"] if isinstance(c, dict) else c
            if m := re.match(r"Sanskrit terms belonging to the root ([\u0900-\u097F]+)", name):
                row.root = slp1(m[1])
                break
        yield row


def _all(d: dict[str, Any], key: str) -> list[dict[str, Any]]:
    return d.get(key, []) + [x for s in d.get("senses", []) for x in s.get(key, [])]


# ---------------------------------------------------------------- translation tables and Hindi

@dataclass(slots=True)
class Box:
    """One meaning of an English word with its Sanskrit and Hindi translations."""
    english: str
    pos: str
    meaning: str
    order: int                                      # 0 = first meaning of the English word
    sanskrit: list[str] = field(default_factory=list)      # SLP1
    hindi: list[str] = field(default_factory=list)         # Devanagari


def boxes(path: Path) -> Iterator[Box]:
    for d in read(path):
        found: dict[str, Box] = {}
        for t in d["translations"]:
            meaning = t.get("sense", "")
            box = found.setdefault(meaning, Box(d["word"], _POS.get(d["pos"], d["pos"]), meaning, len(found)))
            tags = set(t.get("tags", []))
            if t["lang_code"] == "sa":
                if (word := slp1(t["word"])) and "Vedic" not in tags:
                    box.sanskrit.append(word)
            elif _DEVANAGARI.fullmatch(t["word"].replace(" ", "")) and not tags & {"obsolete", "archaic", "rare", "dialectal"}:
                box.hindi += left_out.hindi([t["word"]], "box", d["word"])
        yield from found.values()


def hindi_words(path: Path) -> dict[str, list[str]]:
    """Hindi word -> its English meanings, in order. For searching only; never shown as a gloss."""
    out: dict[str, list[str]] = defaultdict(list)
    for d in read(path):
        word = d.get("word", "")
        if d.get("pos") not in _POS or not _DEVANAGARI.fullmatch(word):
            continue
        for sense in d.get("senses", []):
            if set(sense.get("tags", [])) & (_NOT_A_WORD | {"obsolete", "archaic", "dialectal", "rare"}) or not sense.get("glosses"):
                continue
            for piece in re.split(r"[,;]", re.sub(r"\([^)]*\)", "", sense["glosses"][-1])):
                term = keys.english(piece)
                if term and len(term) < 30 and term not in out[word]:
                    out[word].append(term)
    return {w: t[:8] for w, t in out.items() if t}


def count(path: Path) -> Counter[str]:
    return Counter(d.get("pos", "") for d in read(path))

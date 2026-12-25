"""Digital Corpus of Sanskrit: the word list with English glosses, and how often each word is used in each sense.

`dictionary.csv` gives breadth. `sembank-attestations.xml` counts tagged meanings in the texts, so the common
sense of a word can come first and the common word for a sense can be found.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

from vidyut.lipi import Scheme, transliterate

from .. import keys
from ..records import RawSense, Row
from . import left_out

ID = "dcs"
_VERB = re.compile(r"\d|Denom|Desid|Int|Caus")
_GENDERS = {"m": "m", "f": "f", "n": "n", "mn": "mn", "mf": "mf", "fn": "fn", "djma": "m", "djan": "n"}
_META = re.compile(r"^\W*(?:\[gramm\.\]\s*)?(?:the|a|an|name of the)?\s*(?:root|word|pronoun|sound|syllable|letter|verb|verbal root)\s+['\"]?\S+['\"]?$", re.I)
_META_CONCEPT = re.compile(r"\[word\]|^the (?:root|word|sound|letter) |^\[gramm\.\]")
_GERMAN = frozenset(files(__package__).joinpath("german.txt").read_text(encoding="utf-8").split())      # words found in the file, read by eye
_WORD = re.compile(r"[^\W\d_]+")
_KNOWN_GERMAN = {"Name einer Pflanze": "name of a plant", "Name eines Mannes": "name of a man"}
_BROKEN = re.compile(r"[\ufff0-\uffff\uff61-\uffdf\x00-\x08\x0e-\x1f]")
_TAG = re.compile(r"\[([^\]]*)\]\s*")
_TAGS = {"alchemy": "alchemy", "alchemy:": "alchemy", "alchem.": "alchemy", "gramm.": "grammar", "bot.": "", "rel.": "", "min.": "mineral",
         "medic.": "medicine", "medicine": "medicine", "med.": "medicine", "gemm.": "gem", "erotics": "erotics", "geogr.": "",
         "poet.": "poetic", "zool.": "", "zoo.": "", "arch.": "building", "logic": "logic", "astron.": "astronomy",
         "Sāṃkhya": "Sāṃkhya", "phil.": "philosophy", "jur.": "law", "law": "law", "Tantrism": "Tantra", "tantrism": "Tantra",
         "rhet.": "poetics", "Yoga": "Yoga", "agr.": "farming", "surgery": "surgery", "archery": "archery", "dram.": "drama",
         "astrol.": "astrology"}
_NAME = re.compile(r"^(?:name of|N\. of)\s+", re.I)


@dataclass(slots=True)
class Concept:
    id: str
    name: str
    note: str
    count: int


def slp1(iast: str) -> str:
    return transliterate(iast.replace("\uffb1", "ḷ"), Scheme.Iast, Scheme.Slp1)


def concepts(path: Path) -> dict[str, list[Concept]]:
    """Lexical id -> the senses in which the tagged texts use it. The file is not well-formed XML, so it is read line by line."""
    out: dict[str, list[Concept]] = defaultdict(list)
    ident = name = note = lemma = ""
    count = 0
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if s.startswith("<n "):
                if m := re.search(r">\s*(\d+)\s*<", s):
                    count += int(m[1])
            elif s.startswith("<concept "):
                m = re.search(r'id="([^"]*)"', s)
                ident = m[1] if m else ""
            elif s.startswith("<name>"):
                name, note = s[6:].removesuffix("</name>"), ""
            elif s.startswith("<notes>"):
                note = s[7:].removesuffix("</notes>")
            elif s.startswith("<lexicalization "):
                m = re.search(r'lemma="([^"]*)"', s)
                lemma, count = m[1] if m else "", 0
            elif s.startswith("</lexicalization>") and lemma and count:
                if not _META_CONCEPT.search(note) and "[word]" not in name:
                    out[lemma].append(Concept(ident, re.sub(r"\(\w\)$", "", name).strip(), note, count))
    for found in out.values():
        found.sort(key=lambda c: -c.count)
    return dict(out)


_LABEL_ONLY = re.compile(r"\[indecl|\bḷ [a-zāīūṛ]|: the (?:prefix|particle|root|affix|suffix|preverb)\b")


# "Terminalia Chebula Retz.", "Dalbergia Oujeinensis": some of the botanists are German words too.
_PLANT = re.compile(r"^[A-Z][a-z]+(?:a|um|us|is|es|os|on|ix|yx|ma|en) [A-Za-z]+(?:a|um|us|is|ii|i|e|ens|or|os|ax|ix|ux)\b(?! (?:und|der|des|einer|eines))")


def _nouns() -> dict[str, tuple[str, tuple[str, ...], int | None]]:
    """number in the list -> lemma, genders, only number"""
    text = files(__package__).joinpath("nouns.tsv").read_text(encoding="utf-8")
    lines = [line.split("\t") for line in text.splitlines() if line and line[0] != "#"]
    return {ref: (lemma, tuple(genders), int(number) if number else None) for ref, lemma, genders, number, _ in lines}


def _foreign(text: str) -> bool:
    """German left from an older layer of the file, or a gloss that only repeats Sanskrit."""
    words = _WORD.findall(text)
    if _LABEL_ONLY.search(text):
        return True
    if any(w.lower() in _GERMAN for w in words) and not _PLANT.match(text):
        return True
    whole = text.split()
    return len(whole) > 1 and not text.startswith("=") and all(re.search(r"[^\x00-\x7f]", w) for w in whole)


def _pieces(text: str) -> list[str]:
    out = []
    for piece in text.split(";"):
        piece = _KNOWN_GERMAN.get(piece.strip(), piece.strip()).replace("s\uffdfrdham", "sārdham")
        if not piece or _foreign(piece) or _BROKEN.search(piece) or _META.match(piece):
            continue
        out.append(piece)
    return list(dict.fromkeys(out))


class Neighbours:
    """Which glosses are printed next to each other again and again: 'great' and 'large' are one sense, 'lion' and 'sun' are not."""

    def __init__(self, glosses: list[list[str]]):
        self.single: Counter[str] = Counter()
        self.pair: Counter[tuple[str, str]] = Counter()
        for pieces in glosses:
            terms = [keys.english(p) for p in pieces]
            self.single.update(set(terms))
            self.pair.update({(min(a, b), max(a, b)) for a, b in zip(terms, terms[1:]) if a != b})

    def close(self, a: str, b: str) -> bool:
        a, b = keys.english(a), keys.english(b)
        together = self.pair[min(a, b), max(a, b)]
        return together >= 3 and together / min(self.single[a], self.single[b]) >= 0.08


def _label(piece: str) -> tuple[str, str]:
    """'[medic.] fever' -> ('(medicine) fever', 'technical')."""
    m = _TAG.match(piece)
    if not m:
        return piece, ""
    name, rest = _TAGS.get(m[1], m[1]), piece[m.end():].strip()
    if not name:
        return rest, ""
    return f"({name}) {rest}", "technical"


def _senses(lemma: str, pieces: list[str], found: list[Concept], near: Neighbours) -> list[RawSense]:
    groups: list[list[str]] = []
    names: list[str] = []
    for piece in pieces:
        if _NAME.match(piece):
            names.append(_NAME.sub("", piece))
        elif groups and len(groups[-1]) < 5 and not piece.startswith(("[", "(")) and near.close(groups[-1][-1], piece):
            groups[-1].append(piece)
        else:
            groups.append([piece])
    senses = []
    for group in groups:
        en, usage = _label(", ".join(group))
        if en.strip(" ()"):
            senses.append(RawSense(en, usage=usage, src=ID))
    if names:
        listed = ", ".join(names[:12]) + (", and others" if len(names) > 12 else "")
        senses.append(RawSense(f"name of {listed}", src=ID))
    _count(lemma, senses, found)
    senses.sort(key=lambda s: -s.count)
    return senses


def _count(lemma: str, senses: list[RawSense], found: list[Concept]) -> None:
    """Give each sense the number of times the texts use it; add tagged senses that the word list lacks."""
    own = keys.skeleton(lemma)
    terms = [{keys.english(p) for p in re.split(r"[,;]", s.en)} for s in senses]
    names = [{keys.latin_skeleton(w) for w in re.findall(r"\w+", s.en)} if s.en.startswith("name of") else set() for s in senses]
    for c in found:
        term = keys.english(c.name)
        if not term:
            continue
        hit = next((i for i, t in enumerate(terms) if term in t), None)
        if hit is None and senses and keys.latin_skeleton(c.name) == own:      # the concept is named by the word itself
            hit = 0
        if hit is None and c.name[:1].isupper():
            hit = next((i for i, n in enumerate(names) if keys.latin_skeleton(c.name) in n), None)
        if hit is None:
            hit = next((i for i, t in enumerate(terms) if any(term in x.split() for x in t) and len(term) > 3), None)
        if hit is not None:
            senses[hit].count += c.count
            senses[hit].terms += (c.name,)
        elif c.count >= 2 and c.name[0].isalpha() and not c.note.startswith("...") and not _foreign(f"{c.name}: {c.note}"[:80]) \
                and not _BROKEN.search(c.name + c.note):
            senses.append(RawSense(_named(c), usage="technical" if c.note.startswith("[") else "", count=c.count, src=ID, terms=(c.name,),
                                   where="tagged senses"))
            terms.append({term})
            names.append(set())


def _named(c: Concept) -> str:
    """The concept name; with its definition when the name alone could mean several things."""
    note = re.split(r';\s*"|:\s*"|; e\.g\.', c.note)[0].strip()
    clear = note and len(note) < 90 and c.name[0].islower() and not note.startswith(c.name)
    return f"{c.name}: {note}" if clear else c.name


def rows(folder: Path, tagged: dict[str, list[Concept]]) -> Iterator[Row]:
    lines = [(line.rstrip("\n").split("\t") + [""] * 5)[:5]
             for line in (folder / "dictionary.csv").open(encoding="utf-8")][1:]
    glosses = [left_out.right(_pieces(x[4]), ID, x[0]) for x in lines]
    near, nouns = Neighbours(glosses), _nouns()
    for (ref, word, grammar, preverbs, _), pieces in zip(lines, glosses):
        word = word.strip(" ,").replace("N", "ṇ")
        if not word or _BROKEN.search(word.replace("\uffb1", "")) or re.search(r"[^\w'\uffb1]", word):
            continue
        found = [c for c in tagged.get(ref, []) if left_out.right([c.name], ID, ref)]
        row = Row(ID, ref, slp1(word), "n", count=sum(c.count for c in found))
        if _VERB.search(grammar):
            row.pos, row.klass, row.parts = "v", grammar, (slp1(preverbs),) if preverbs else ()
        elif grammar in ("adj", "mfn"):
            row.pos, row.genders = "adj", ("m", "f", "n")
        elif grammar == "ind":
            row.pos = "ind"
        elif grammar == "pron":
            row.pos, row.genders = "pron", ("m", "f", "n")
        elif grammar == "nr":
            row.pos, row.genders = "num", ("m", "f", "n")
        elif grammar in _GENDERS:
            row.genders = tuple(_GENDERS[grammar])
        if ref in nouns:
            listed = row.lemma
            row.lemma, row.genders, row.only_number = nouns[ref]
            row.spelled = listed if listed != row.lemma else ""
            row.pos = "n"
        row.senses = _senses(row.lemma, pieces, found, near)
        yield row

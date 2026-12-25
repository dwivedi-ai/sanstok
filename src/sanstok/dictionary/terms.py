"""How strongly an English or Hindi word points to an entry.

Two questions decide: is this meaning central to the Sanskrit word, and is the Sanskrit word the usual one for
this meaning? The tagged texts answer both for common words; elsewhere the place in the gloss list must do.
The result is multiplied by how common the word is, so "water" gives jalam and not a rare synonym.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict
from collections.abc import Iterable

from . import keys
from .merge import Word
from .records import RawSense
from .sources.dcs import Concept

_BASE = {"glosses": 1.0, "dcs": 0.62, "wiktionary": 0.66, "ashtadhyayi": 0.55, "vaidya": 0.6}
_NAME = re.compile(r"^(?:a |an )?(?:name|epithet)s? of ")


def score(relevance: float, popularity: float) -> float:
    return round(relevance * (0.4 + 0.6 * popularity), 5)


def _pieces(en: str) -> list[str]:
    head, colon, _ = en.partition(": ")
    return [p for p in re.split(r"[,;]", re.sub(r"\([^)]*\)", "", head if colon else en)) if p.strip()]


def _merge(table: dict[str, float], term: str, value: float) -> None:
    """Sources that agree make a link stronger, but never stronger than certain."""
    old = table.get(term, 0.0)
    table[term] = min(1.0, max(old, value) + 0.12 * min(old, value))


_NEXT_SENSE, _NEXT_GLOSS = 0.85, 0.93                # the second meaning is less central than the first
_BESIDE_OURS = 0.65                                 # a meaning that our own hand-written entry does not list is seldom a central one


def english(word: Word, concepts: list[Concept], strongest: dict[str, int], links: Iterable[tuple[str, float]] = ()) -> dict[str, float]:
    table: dict[str, float] = {}
    place = 0
    ours = bool(word.own)
    for s in word.senses:
        core = bool(s.id)
        base = 1.0 if core else _BASE.get(s.src, 0.6) * (0.5 if s.usage in ("vedic", "technical") else 1.0) * (_BESIDE_OURS if ours else 1.0)
        if _NAME.match(s.en):
            for name in re.split(r", ", _NAME.sub("", s.en)):
                if (term := keys.english(name)) and len(term) > 2:
                    _merge(table, term, 0.3)
            continue
        for j, piece in enumerate(_pieces(s.en)):
            term = keys.english(piece)
            if term and len(term) < 48:
                _merge(table, term, base * _NEXT_SENSE ** place * _NEXT_GLOSS ** j)
        for extra in s.terms:                               # what a source said in other words
            if (term := keys.english(extra)) and term not in table and len(term) < 48:
                table[term] = 0.6 * base * _NEXT_SENSE ** place
        place += 1
    listed = set(table) if ours else set()                # where we have written the meanings, their order is decided
    total = sum(c.count for c in concepts)
    for c in concepts:
        if (term := keys.english(c.name)) and term not in listed:
            share = c.count / total
            usual = math.log1p(c.count) / math.log1p(max(strongest.get(c.id, 1), 20))
            _merge(table, term, 0.35 * share ** 0.5 + 0.6 * usual * min(1.0, 0.4 + share * 2))
    for term, value in links:
        _merge(table, term, value)
    return table


def strongest(tagged: dict[str, list[Concept]]) -> dict[str, int]:
    """For each meaning, how often its commonest word is used."""
    out: dict[str, int] = defaultdict(int)
    for found in tagged.values():
        for c in found:
            out[c.id] = max(out[c.id], c.count)
    return out


def hindi(senses: list[RawSense], unplaced: Iterable[str] = ()) -> dict[str, float]:
    table: dict[str, float] = {}
    place = 0
    for s in senses:
        if not s.hi:
            continue
        base = 1.0 if s.id else 0.8
        for j, piece in enumerate(re.split(r"[,;/]", s.hi)):
            if term := keys.hindi(piece):
                _merge(table, term, base * _NEXT_SENSE ** place * _NEXT_GLOSS ** j)
        place += 1
    for text in unplaced:
        for piece in re.split(r"[,;/]", text):
            if (term := keys.hindi(piece)) and term not in table:
                table[term] = 0.5
    return table

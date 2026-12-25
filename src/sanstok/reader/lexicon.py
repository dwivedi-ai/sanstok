"""How likely a string is as a word of a text. This is about frequency only; `analysis` says what a word can be.

A cost is minus the base-10 logarithm of a probability: a word met once in a thousand costs 3. Counts come from the
corpus. A form the corpus lacks but a word list knows gets a small share of the count of its dictionary word, so a rare
form of a common word is cheaper than any form of a word nobody uses.
"""

from __future__ import annotations

import re
from array import array
from bisect import bisect_left
from functools import lru_cache
from itertools import batched
from math import log10, sqrt
from time import monotonic
from typing import Any, NamedTuple

import msgpack

from .. import corpus, dictionary
from ..contracts import Analysis, Features
from ..dictionary import lookup, lookup_form
from ..paths import MissingData, need
from ..text import normalize
from ..text.sounds import VOWELS
from . import names
from .endings import Reading, possible_stems
from .make import FORMAT, KINDS

LONGEST_WORD = 24                                            # letters; longer words are compounds and are found by their members
UNSEEN = 0.25                                                # occurrences given to a form that the corpus should have
_OWN = 0.5                                                   # ... and at most to a form of the learner's own words
NAMED = 10                                                   # ... and to a listed name in the nominative
NOBODY = 0.004                                               # ... and to a form of a word that the corpus lacks too
_SHORT = (0, 10**9, 100, 4)                                  # occurrences that a word of one, two or three letters must have
_WITH_ITI = re.compile("ity(?!Ad|ant|aka)..")               # ityarTaH: iti + arTaH, though the corpus has it as one word now and then
_REMEMBERED = 40_000                                         # words kept at hand by each of the functions below, about 6 MB each


class Use(NamedTuple):
    """What the corpus takes a form for, and how often as a word of its own and at the end of a compound."""
    lemma: str
    lemma_id: int
    features: Features
    free: int
    last: int


class _Lines:
    """Many short strings kept as one block of bytes, a tenth of the memory a list of them needs."""

    def __init__(self, text: bytes) -> None:
        self.text = text
        self.starts = array("I", [0])
        self.starts.extend(m.end() for m in re.finditer(rb"\n", text))
        self.starts.append(len(text) + 1)

    def __len__(self) -> int:
        return len(self.starts) - 1

    def __getitem__(self, i: int) -> bytes:
        return self.text[self.starts[i] : self.starts[i + 1] - 1]


class Tables:
    """400,000 sorted words, searched by halving, with their counts and uses."""

    def __init__(self, raw: dict[str, Any]) -> None:
        if raw["format"] != FORMAT:
            raise MissingData("data/reader.msgpack was made by an older version. Run: uv run sanstok setup")
        self.words = _Lines(raw["words"].encode())
        self.uses = _Lines(raw["uses"].encode())
        self.free, self.last, self.member = (array("I", raw[kind]) for kind in KINDS)
        self.total = max(1, sum(self.free) + sum(self.last) + sum(self.member))
        self.lemmas: dict[int, str] = raw["lemmas"]
        self.features = [Features(**f) for f in raw["features"]]
        self.lemma_of: dict[str, str] = raw["lemma_of"]                         # rAja -> rAjan, mahA -> mahat

    def place(self, word: str) -> int | None:
        key = word.encode()
        i = bisect_left(self.words, key, 0, len(self.words))
        return i if i < len(self.words) and self.words[i] == key else None


class _Loaded:
    stamp: tuple[str, int] | None = None
    tables: Tables
    checked = 0.0


_LOOK_AGAIN = 2.0                                            # seconds after which a rebuilt file is noticed


def tables() -> Tables:
    now = monotonic()
    if _Loaded.stamp is None or now - _Loaded.checked > _LOOK_AGAIN:
        _Loaded.checked = now
        path = need("reader.msgpack")
        stamp = str(path), path.stat().st_mtime_ns
        if stamp != _Loaded.stamp:
            _Loaded.tables = Tables(msgpack.unpackb(path.read_bytes(), strict_map_key=False))
            _Loaded.stamp = stamp
            for cache in (free_cost, last_cost, member_cost, _guessed_count, _own_count, name_count, counts):
                cache.cache_clear()
    return _Loaded.tables


# ------------------------------------------------------------------ counts

class Counts(NamedTuple):
    free: int
    last: int
    member: int


@lru_cache(maxsize=_REMEMBERED)
def counts(word: str) -> Counts:
    t = tables()
    i = t.place(word)
    return Counts(0, 0, 0) if i is None else Counts(t.free[i], t.last[i], t.member[i])


def uses(word: str) -> list[Use]:
    """What the corpus takes this form for, as a word of its own or at the end of a compound; commonest first."""
    t = tables()
    i = t.place(word)
    if i is None or not t.uses[i]:
        return []
    numbers = list(map(int, t.uses[i].split()))
    return [Use(t.lemmas[lemma], lemma, t.features[f], free, last) for lemma, f, free, last in batched(numbers, 4)]


@lru_cache(maxsize=4_000)
def locative_share(stem: str) -> float | None:
    """How often the corpus has a noun in the locative singular; None if it does not know the noun. High for places, low for persons."""
    ending = _LOCATIVES.get(stem[-1:])
    whole = corpus.lemma_count(stem) if ending else 0
    return sum(u.free for u in uses(stem[:-1] + ending) if u.features.case == 7 and u.lemma == stem) / whole if ending and whole else None


_LOCATIVES = {"a": "e", "A": "AyAm", "I": "yAm", "i": "O", "u": "O", "f": "ari"}


def cost(count: float) -> float:
    return log10(tables().total / count)


@lru_cache(maxsize=_REMEMBERED)
def free_cost(word: str, edge: bool = False) -> float | None:
    """As a word of its own. None when neither the corpus nor a word list knows the form. `edge` is for the first and last word
    between two spaces: only there our own dictionary is asked too, because that takes ten times as long."""
    seen = max(counts(word).free, name_count(word) if edge else 0.0)
    if len(word) < 4 and seen < _SHORT[len(word)]:           # ci, tE, Im, atA and lone letters: grammarians' talk or slips of the corpus
        return None
    if _WITH_ITI.match(word):
        return None
    if seen:
        return cost(seen)
    guessed = max(*_guessed_count(word), *(_own_count(word) if edge else ()))
    return cost(guessed) if guessed else None


@lru_cache(maxsize=_REMEMBERED)
def last_cost(word: str, edge: bool = False) -> float | None:
    """As the inflected last member of a compound: nouns, adjectives and participles, and words such as -sTaH that need a compound."""
    seen = counts(word).last
    if _WITH_ITI.match(word):
        return None
    if seen:
        return cost(seen)
    nominal = max(_guessed_count(word)[0], _own_count(word)[0] if edge else 0.0)
    if not nominal:
        return None
    return cost(max(nominal, 0.1 * min(counts(word).free, 50)))


@lru_cache(maxsize=_REMEMBERED)
def member_cost(stem: str) -> float | None:
    """As an earlier member, in the shape it has there: rAja, mahA, kfta."""
    seen = counts(stem).member
    if seen:
        return cost(seen)
    if len(stem) < 2:
        return None
    shapes = _NOMINATIVES.get(stem[-1])
    if shapes is None:
        return None
    best = max(_stem_count(stem, stem[: len(stem) - cut] + ending) for cut, ending in shapes)
    return cost(best / 3) if best else None


# The nominative of a stem by its last letter: (letters lost, ending). rAjan and the like have counts of their own.
_NOMINATIVES = {"a": ((0, "H"), (0, "m")), "i": ((0, "H"), (0, "")), "u": ((0, "H"), (0, "")), "f": ((1, "A"),), "A": ((0, ""),), "I": ((0, ""),)}


def _stem_count(stem: str, nominative: str) -> float:
    """What a stem is worth if a word list has it: its nominative must be there, as a form of this very stem."""
    best = 0.0
    for spelled in lookup._kosha_spellings(nominative):
        for e in lookup._kosha().get(spelled):
            if type(e).__name__.endswith("Tinanta") or e.is_avyaya or lookup._name(e.vacana) != "Eka":
                continue
            base = e.pratipadika_entry
            if type(base).__name__.endswith("Krdanta"):
                if lookup._name(e.vibhakti) == "Prathama":
                    best = max(best, _krt_worth(base))
            elif base.lemma == stem:
                best = max(best, _share(_noun_count(stem)))
    if not best:
        best = max((NOBODY + 0.1 * a.score**2 for a in lookup._own(nominative) if a.lemma.slp1 == stem and a.features.case == 1), default=0.0)
    return best


def _krt_worth(stem: Any) -> float:
    return _share(_verb_count(stem.dhatu_entry)) * _KRT_WORTH.get(lookup._name(stem.krt), 0.05)


def member_lemma(stem: str) -> str:
    """The dictionary word behind the shape a member has: rAja is rAjan."""
    return tables().lemma_of.get(stem, stem)


def is_attested(word: str) -> bool:
    """In the corpus more than once, or in our own dictionary's tables."""
    return counts(word).free > 1 or any(a.source == "forms" for a in lookup_form(word)) or bool(indeclinables(word))


def is_verb_form(word: str) -> bool:
    """A quick look in the word lists, to save the slow one."""
    return _guessed_count(word)[1] > 0 or _own_count(word)[1] > 0


def dictionary_cost(word: str) -> float | None:
    """For a word that stands between spaces: our own word list also counts, with its modern words."""
    known = free_cost(word, edge=True)
    if known is not None:
        return known
    found = [*lookup_form(word), *indeclinables(word)]
    return cost(max(NOBODY + _own_worth(a) for a in found)) if found else None


@lru_cache(maxsize=10_000)
def indeclinables(word: str) -> tuple[Analysis, ...]:
    """Dictionary words that never change and are spelled exactly so; the index of forms lacks many of them."""
    return tuple(Analysis(lemma=e.lemma, entry_id=e.id, features=Features(pos="ind"), score=round(0.3 + 0.6 * e.count / (e.count + 50), 4),
                          source="forms") for e in dictionary.by_lemma(word) if e.pos == "ind")


# ------------------------------------------------------------------ words the corpus lacks

def _share(count: int) -> float:
    return NOBODY + UNSEEN * count / (count + 20)


@lru_cache(maxsize=_REMEMBERED)
def _guessed_count(word: str) -> tuple[float, float]:
    """What a form that only a word list has is worth, as a noun form and as a verb form or indeclinable."""
    nominal = verbal = 0.0
    if not any(c in VOWELS for c in word):
        return nominal, verbal
    kosha = lookup._kosha()
    for spelled in lookup._kosha_spellings(word):
        for e in kosha.get(spelled):
            if type(e).__name__.endswith("Tinanta"):
                verbal = max(verbal, _share(_verb_count(e.dhatu_entry)))
                continue
            stem = e.pratipadika_entry
            if type(stem).__name__.endswith("Krdanta"):
                worth = _krt_worth(stem)
            else:
                worth = _share(_noun_count(stem.lemma))
            if e.is_avyaya:
                verbal = max(verbal, worth)
            else:
                nominal = max(nominal, worth * place(lookup._VIBHAKTI.get(lookup._name(e.vibhakti)), lookup._VACANA.get(lookup._name(e.vacana))))
    return nominal, verbal


# How often a noun stands in each case, for one time in the nominative singular: DCS, 1.25 million nouns and adjectives.
_PLACES = {
    1: (1.0, 0.013, 0.167), 2: (0.539, 0.007, 0.096), 3: (0.164, 0.003, 0.091), 4: (0.025, 0.001, 0.002),
    5: (0.068, 0.001, 0.003), 6: (0.134, 0.003, 0.07), 7: (0.219, 0.002, 0.028), 8: (0.096, 0.001, 0.005),
}


def place(case: int | None, number: int | None) -> float:
    """The root of that share, because a form we ask about was written by somebody: rare places are rarer, but not so much."""
    return sqrt(_PLACES[case][number - 1]) if case and number else 1.0


@lru_cache(maxsize=10_000)
def _own_count(word: str) -> tuple[float, float]:
    """The same for our own tables, which have the learner's words, modern ones too."""
    nominal = verbal = 0.0
    for a in lookup._own(word) if len(word) > 2 else ():
        worth = NOBODY + _own_worth(a)
        nominal, verbal = (max(nominal, worth), verbal) if a.features.case else (nominal, max(verbal, worth))
    return nominal, verbal


def _own_worth(a: Analysis) -> float:
    """The score of the dictionary is half how common the word is, half how common the place in the table is."""
    f = a.features
    common = max(0.0, 2 * a.score - lookup.prior(f))
    return _OWN * common * common * (place(f.case, f.number) if f.case else lookup.prior(f))


@lru_cache(maxsize=10_000)
def name_count(word: str) -> float:
    """What a form of a listed name is worth: a learner writes about friends and towns that no old text has."""
    if names.unchanging(word):
        return NAMED
    return NAMED * max((name_share(r) for r in possible_stems(word, lambda r: r.gender in names.genders(r.stem))), default=0.0)


def name_share(r: Reading) -> float:
    return place(r.case, r.number) * (1.0 if r.number == 1 else 0.2)


# Any root can make any of these words, but only the first few are common.
_KRT_WORTH = {"kta": 1.0, "Satf": 0.6, "SAnac": 0.6, "ktavatu": 1.0, "ktvA": 1.0, "lyap": 1.0, "tumun": 1.0, "tavya": 0.6,
              "anIyar": 0.4, "yat": 0.3, "Ryat": 0.3, "kyap": 0.2, "lyuw": 0.2, "tfc": 0.1}


@lru_cache(maxsize=20_000)
def _noun_count(stem: str) -> int:
    return corpus.lemma_count(normalize(stem))


def _verb_count(d: Any) -> int:
    dhatu = d.dhatu
    return _root_count(dhatu.aupadeshika, int(dhatu.gana), tuple(dhatu.prefixes), tuple(lookup._name(s) for s in dhatu.sanadi), d)


_root_counts: dict[tuple, int] = {}


def _root_count(*key: Any) -> int:
    *name, d = key
    found = _root_counts.get(tuple(name))
    if found is None:
        hit = lookup._verb(d)
        found = _root_counts[tuple(name)] = corpus.lemma_count(hit[2], "v") if hit else 0
    return found

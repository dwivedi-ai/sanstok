"""What each word can be, and how likely that is for someone writing plain prose today.

The reader's scores come from old books. There a verb in -taH is rare, a rare root is not, and a word that is both a
noun and a participle is counted twice. The costs here put that right before the words are fitted together.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from math import log

from ..contracts import Analysis, Features, Word

EVERYDAY = frozenset({"asmad", "yuzmad", "tad", "etad", "idam", "kim", "Bavat"})
_LEANING = frozenset({"me", "te", "mA", "tvA", "nO", "vAm", "naH", "vaH"})   # these never begin a sentence (8.1.18-23)
_OFTEN_A_WORD = frozenset({None, "ta", "ya_gerundive", "tavya", "aniya"})   # kArya "task", paRqita "learned man"
_KEPT_ANALYSES = 7
_RARER_ROOT = 1.0                                            # DAvati is a form of DAv, and in an old rule also of sf
_TWICE_LISTED = 1.0                                          # paRqita is a word of its own before it is a form of paRq
_AS_ADVERB = 0.3                                             # maDuram gAyati: sings sweetly
_COULD_BE = 0.05
_RARE_AT_MOST = 0.9                                          # verbs in -taH and all duals are rare in old books, not with us
_WRITTEN = frozenset({"lat", "lan", "lrt", "lot", "vidhilin"})
_OTHER_NEUTER = 0.6                                          # vacanam looks the same as subject and as object
_AGREEING_KRT = frozenset({None, "ta", "tavat", "at", "tavya", "aniya", "ya_gerundive"})


@dataclass(frozen=True)
class Seen:
    """A word of the sentence with one of its analyses."""
    index: int
    text: str
    start: int
    end: int
    analysis: Analysis | None
    adverb: bool = False                                     # an adjective telling how: it has a case but no noun
    like: frozenset[tuple] = frozenset()                     # every case, number and gender it could have beside a noun

    @property
    def f(self) -> Features | None:
        return self.analysis.features if self.analysis else None

    @property
    def lemma(self) -> str:
        return self.analysis.lemma.slp1 if self.analysis else ""

    @property
    def id(self) -> str:
        return self.analysis.entry_id or "" if self.analysis else ""

    @property
    def case(self) -> int:
        return self.f.case or 0 if self.f and not self.adverb else 0

    @property
    def finite(self) -> bool:
        return bool(self.f and self.f.lakara)

    @property
    def krt(self) -> str:
        return self.f.krt or "" if self.f else ""

    @property
    def is_noun(self) -> bool:
        """Can stand by itself, not only beside a noun."""
        return bool(self.f and self.case and (self.f.pos in ("n", "name") or self.lemma in ("asmad", "yuzmad", "Bavat")))


def options(word: Word, faint: float) -> list[tuple[Seen, float]]:
    """The analyses worth weighing, with a cost: 0 for the best. `faint` is the least share of the best score that counts."""
    if not word.analyses:
        return [(Seen(word.index, word.text.slp1, word.start, word.end, None), 0.0)]
    having = {a.entry_id for a in word.analyses if a.features.krt == "tavat"}
    usable = [a for a in word.analyses if a.features.krt != "ta" or a.entry_id not in having]   # the corpus calls dfzwavAn a form of dfzwa
    best = max(a.score for a in usable) or 1.0
    like = frozenset((a.features.case, a.features.number, a.features.gender) for a in usable
                     if a.score >= _COULD_BE * best and _describes(a) and not _noun_as_well(a, usable))
    kept: dict[tuple, tuple[Seen, float]] = {}
    for a in sorted(usable, key=lambda a: -a.score):
        if a.score < faint * best:
            break
        f = a.features
        key = (a.lemma.slp1, f.pos, f.gender, f.case, f.number, f.person, f.lakara, f.krt, f.voice, f.derived)
        if _outshone(a, usable) or _also_past(a, usable) or word.index == 0 and word.text.slp1 in _LEANING and a.lemma.slp1 in ("asmad", "yuzmad"):
            continue
        cost = _cost(a, usable, best)
        seen = Seen(word.index, word.text.slp1, word.start, word.end, a, like=like)
        kept.setdefault(key, (seen, cost))
        if f.pos == "adj" and not f.krt and (f.case, f.number, f.gender) == (2, 1, "n") and not _noun_as_well(a, usable):
            kept.setdefault((*key, "adverb"), (replace(seen, adverb=True), cost + _AS_ADVERB))
    return sorted(kept.values(), key=lambda k: k[1])[:_KEPT_ANALYSES]


def _cost(a: Analysis, usable: Sequence[Analysis], best: float) -> float:
    f = a.features
    cost = -log(max(a.score, 0.001) / best)
    if f.lakara in _WRITTEN or not f.lakara and f.number == 2:
        cost = min(cost, _RARE_AT_MOST)
    if f.gender == "n" and f.case in (1, 2):
        cost = min(cost, _OTHER_NEUTER - log(max(_twin(a, usable), 0.001) / best))
    if _rarer_root(a, usable):
        cost += _RARER_ROOT
    return cost + _TWICE_LISTED * (_listed_better(a, usable) + _lesser_twin(a, usable))


def _describes(a: Analysis) -> bool:
    f = a.features
    return f.pos in ("adj", "pron", "num") and bool(f.case) and f.krt in _AGREEING_KRT


def _outshone(a: Analysis, all_of_them: Sequence[Analysis]) -> bool:
    """aham is "I" and saH is "he", whatever rare nouns are spelled the same."""
    f = a.features
    if f.lakara or not f.case or a.lemma.slp1 in EVERYDAY:
        return False
    return any(b.lemma.slp1 in EVERYDAY and b.features.pos == "pron" and b.score > a.score / 2 for b in all_of_them)


def _also_past(a: Analysis, all_of_them: Sequence[Analysis]) -> bool:
    """ahan is the everyday past of han; some lists call it an aorist as well. The meaning is the same."""
    f = a.features
    return f.lakara == "lun" and any(b.entry_id == a.entry_id and b.features.lakara == "lan" and (b.features.person, b.features.number)
                                     == (f.person, f.number) for b in all_of_them)


def _listed_better(a: Analysis, all_of_them: Sequence[Analysis]) -> bool:
    """The same form is both a participle and a word of its own; true for the one that scores less."""
    f = a.features
    if not f.case or f.krt not in _OFTEN_A_WORD or f.pos == "pron":
        return False
    same = (b for b in all_of_them if (b.features.case, b.features.number, b.features.gender) == (f.case, f.number, f.gender))
    return any((b.features.krt is None) != (f.krt is None) and b.features.krt in _OFTEN_A_WORD and b.score > a.score for b in same)


def _twin(a: Analysis, all_of_them: Sequence[Analysis]) -> float:
    """The better score of a neuter's nominative and accusative."""
    f = a.features
    return max(b.score for b in all_of_them if b.entry_id == a.entry_id and b.features.krt == f.krt and b.features.case in (1, 2)
               and (b.features.number, b.features.gender) == (f.number, "n"))


def _lesser_twin(a: Analysis, all_of_them: Sequence[Analysis]) -> bool:
    """maDura "sweet" is also listed as a noun, "sweetness"; the much rarer of such a pair is hardly meant."""
    pair = {"adj", "n"}
    return a.features.pos in pair and not a.features.krt and any(
        b.lemma.slp1 == a.lemma.slp1 and b.features.pos in pair - {a.features.pos} and not b.features.krt and _shape(b) == _shape(a)
        and a.score < 0.6 * b.score for b in all_of_them)


def _rarer_root(a: Analysis, all_of_them: Sequence[Analysis]) -> bool:
    """The same form of another verb that is likelier, or of a verb the dictionary has when it does not have this one."""
    if not a.features.lakara and not a.features.krt:
        return False
    same = (b for b in all_of_them if b.entry_id != a.entry_id and _shape(b) == _shape(a))
    return any(b.entry_id and (b.score > a.score or not a.entry_id) for b in same)


def _shape(a: Analysis) -> tuple:
    f = a.features
    return f.lakara, f.krt, f.person, f.number, f.voice, f.case, f.gender


def _noun_as_well(a: Analysis, all_of_them: Sequence[Analysis]) -> bool:
    """pApam is "evil", the thing, sooner than "evilly"."""
    return any(b.features.pos in ("n", "name") and (b.features.case, b.features.number) == (a.features.case, a.features.number) and b.score > a.score
               for b in all_of_them)

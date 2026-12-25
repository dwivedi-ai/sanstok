"""What a word of ours is in its own sentence.

nagare is "in the town" and "two towns", paWati "reads" and "in the one who reads". Measured against the wrong one, a
slip gets a false name, and the learner is told something untrue. The reader sees the neighbours; the skills an
exercise trains tell of a word that stands alone.
"""

from __future__ import annotations

from collections.abc import Sequence
from functools import lru_cache
from typing import NamedTuple

from .. import library, reader
from ..contracts import Features
from ..text import deva, normalize
from . import words

_BEING = {"as.v2", "BU.v1", "vft.v1"}
_BEFORE_THE_VERB = {"tva", "ya_absolutive", "tum"}
_FOR_A_VERB = {"ta", "tavat", "tavya", "aniya", "ya_gerundive"}
_NAMES_OF_DOERS = {"aka", "a_noun", "ana_noun", "ti_noun", "tf"}
_NUMBERS = {"s": 1, "d": 2, "p": 3}


class _Word(NamedTuple):
    word: str
    features: Features
    entry_id: str | None


class Place(NamedTuple):
    cases: tuple[int | None, ...]
    number: int | None
    person: int | None
    lakara: str | None
    krt: str | None

    def fits(self, f: Features) -> bool:
        return f.case in self.cases and (f.number, f.person, f.lakara or None, f.krt or None) == self[1:]


def places(sentences: Sequence[Sequence[str]], skills: Sequence[str] = ()) -> dict[str, Place]:
    """Of every word, where it stands. Empty when nobody can say."""
    if len(sentences) == 1 and len(sentences[0]) == 1 and (told := _by_skill(sentences[0][0], tuple(skills))):
        return {sentences[0][0]: told}
    return dict(_read(" । ".join(deva(" ".join(s)) for s in sentences)))


@lru_cache(maxsize=2048)
def _read(sentences: str) -> tuple[tuple[str, Place], ...]:
    try:
        read = reader.read(sentences).sentences
    except Exception:                              # then the likeliest reading of the word alone has to do
        return ()
    out: list[tuple[str, Place]] = []
    for sentence in read:
        found = [_Word(normalize(w.text.slp1), a.features, a.entry_id) for w in sentence.words if w.analyses for a in [w.analyses[w.chosen]]]
        has_verb = any(w.features.lakara for w in found)
        for at, (word, f, _) in enumerate(found):
            verb = _as_verb(word) if f.krt == "at" and not has_verb else None      # sEnikO calataH: a sentence wants its verb
            place = _place(verb or f)
            if f.krt in _NAMES_OF_DOERS:
                place = _as_noun(word, place)
            if f.krt == "at" or f.pada == "A":
                place = _polite_you(word) or place
            if place.cases in ((1,), (2,)) and _looks_alike(word, place.number):
                place = place._replace(cases=(_doer_or_object(found, at) or place.cases[0],))
            out.append((word, _with_its_likes(word, place)))
    return tuple(out)


def _place(f: Features) -> Place:
    return Place((f.case,), f.number, f.person, f.lakara or None, f.krt or None)


def _with_its_likes(word: str, place: Place) -> Place:
    """guroH is "from" and "of", BavadByaH "to" and "from": of these the reader's choice comes first, but the others stay."""
    if place.cases[0] in (None, 1, 2, 8):
        return place
    likes = {r.features.case for r in words.readings(word) if r.features.number == place.number and (r.features.krt or None) == place.krt}
    return place._replace(cases=(*place.cases, *sorted(c for c in likes if c and 2 < c < 8 and c not in place.cases)))


def _polite_you(word: str) -> Place | None:
    """Bavate, BavatA: in these sentences the respectful "you", hardly ever "being"."""
    return next((_place(r.features) for r in words.readings(word) if r.entry_id == "Bavat.pron"), None)


def _as_noun(word: str, place: Place) -> Place:
    """Sikzaka is a teacher before it is "one who teaches": then the reader's case speaks of a word we do not mean."""
    first = words.readings(word)[0]
    if first.features.krt or first.features.lakara:
        return place
    cases = [r.features.case for r in words.readings(word) if r.entry_id == first.entry_id and r.features.case not in (None, 8)]
    return Place((place.cases[0] if place.cases[0] in cases else first.features.case,), first.features.number, None, None, None)


# ------------------------------------------------------------------ doer or object?

def _looks_alike(word: str, number: int | None) -> bool:
    """A neuter word has one form for both, and the reader is often no surer than a coin."""
    found = words.readings(word)
    neuter = (r.features for r in found if r.entry_id == found[0].entry_id and r.features.gender == "n")
    return {1, 2} <= {f.case for f in neuter if f.number == number}


def _doer_or_object(found: list[_Word], at: int) -> int | None:
    """What the verb leaves open to it. None when the verb does not tell."""
    governor = next((w for w in found[at + 1 :] if w.features.lakara or w.features.krt in _BEFORE_THE_VERB), None)
    governor = governor or next((w for w in found if w.features.lakara), None)
    if governor is None:                           # mayA patraM paWitam, but saH nagaraM gataH
        told = next((w for w in found if w.features.krt in _FOR_A_VERB), None)
        return None if told is None else 1 if _looks_alike(told.word, told.features.number) and told.features.krt != "tavat" else 2
    f = governor.features
    if f.krt:
        return 2
    if governor.entry_id in _BEING or f.voice == "passive" or not f.derived and not _may_have_object(governor.entry_id):
        return 1
    return 2 if f.person in (1, 2) or any(_only_nominative(w.word) for i, w in enumerate(found) if i != at) else None


def _only_nominative(word: str) -> bool:
    found = words.readings(word)
    return bool(found) and {r.features.case for r in found if r.entry_id == found[0].entry_id} - {8} == {1}


@lru_cache(maxsize=1024)
def _may_have_object(entry_id: str | None) -> bool:
    try:
        known = library.frames(entry_id or "", derived="", voice="active")
    except Exception:
        return True
    return not known or any(2 in f.cases for f in known)


def _as_verb(word: str) -> Features | None:
    return next((r.features for r in words.readings(word) if r.features.lakara), None)


@lru_cache(maxsize=2048)
def _by_skill(word: str, skills: tuple[str, ...]) -> Place | None:
    """case.1.d and tense.lat.3.d name one place of a table."""
    found = [r.features for r in words.readings(word)]
    for parts in (s.split(".") for s in skills):
        if parts[0] == "case" and len(parts) == 3:
            f = next((f for f in found if f.case == int(parts[1]) and f.number == _NUMBERS.get(parts[2]) and not f.krt), None)
        elif parts[0] == "tense" and len(parts) == 4:
            f = next((f for f in found if (f.lakara, str(f.person), f.number) == (parts[1], parts[2], _NUMBERS.get(parts[3]))), None)
        else:
            continue
        if f:
            return _place(f)
    return None

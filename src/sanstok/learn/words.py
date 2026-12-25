"""What a word is and which forms it may take: the dictionary asks, the form engine decides."""

from __future__ import annotations

import re
from collections.abc import Iterator
from functools import lru_cache
from typing import NamedTuple

from .. import dictionary, forms, sandhi
from ..contracts import Entry, Features, NominalSpec
from ..text import normalize
from .loading import syllabus

FINITE = ("lat", "lan", "lrt", "lot", "vidhilin")
FIXED = ("tva", "ya_absolutive", "tum")
DECLINED = ("ta", "tavat", "at", "ana", "ya_passive", "tavya", "aniya", "ya_gerundive")
_GOOD = ("usual", "permitted")


class Reading(NamedTuple):
    entry_id: str
    features: Features
    score: float


def entry(entry_id: str) -> Entry | None:
    return _entry(entry_id)


@lru_cache(maxsize=4096)
def _entry(entry_id: str) -> Entry | None:
    e = dictionary.get(entry_id)
    if e and e.pos == "pron" and e.nominal and e.nominal.feminine.endswith("A"):
        # Told "tA", the form engine inflects a noun: tAnAm. Left to itself it knows the pronoun: tAsAm.
        return e.model_copy(update={"nominal": e.nominal.model_copy(update={"feminine": ""})})
    return e


def standing(e: Entry) -> str:
    """The lemma as it stands before a pause: namaH, punaH."""
    return sandhi.pausa(normalize(e.lemma.slp1))


# ------------------------------------------------------------------ word -> readings

@lru_cache(maxsize=20000)
def readings(word: str) -> tuple[Reading, ...]:
    """Every word of the dictionary that has this form, the likeliest first."""
    found = [Reading(a.entry_id, a.features, a.score) for a in dictionary.lookup_form(word) if a.entry_id]
    return tuple(sorted(found, key=lambda r: -r.score)) or tuple(_from_course(normalize(word)))


def _from_course(word: str) -> Iterator[Reading]:
    """Words of the course that the form index and the Kosha miss (bAlikA, CAtrA). Only those that begin alike are tried."""
    for entry_id, start in _course_starts():
        if word.startswith(start) and len(word) - len(start) < 9:
            for form, features in all_forms(entry_id):
                if form == word:
                    yield Reading(entry_id, features, 0.5)


@lru_cache(maxsize=1)
def _course_starts() -> tuple[tuple[str, str], ...]:
    out = []
    for lesson in syllabus().values():
        for entry_id in lesson["words"]:
            lemma, _, pos = normalize(entry_id).rpartition(".")
            if not pos.startswith("v") and pos not in ("pron", "num"):
                out.append((entry_id, lemma[:-1] if len(lemma) > 3 and pos != "ind" else lemma))
    return tuple(out)


# ------------------------------------------------------------------ entry -> forms

@lru_cache(maxsize=512)
def all_forms(entry_id: str) -> tuple[tuple[str, Features], ...]:
    """The usual and permitted forms of a noun-like word or indeclinable, or of a verb in the everyday tenses."""
    e = entry(entry_id)
    if e is None:
        return ()
    if e.nominal:
        return tuple(_cells(forms.decline(e.nominal)))
    if e.verb is None:
        return ((standing(e), Features(pos=e.pos)),)
    out: list[tuple[str, Features]] = []
    for lakara in FINITE:
        out += _cells(forms.conjugate(e.verb, lakara))
    for krt in FIXED:
        out += [(normalize(f.text.slp1), f.features) for f in forms.nonfinite(e.verb, krt) if f.status in _GOOD]
    for krt in ("ta", "tavat"):
        if spec := forms.participle(e.verb, krt):
            out += [(w, f.model_copy(update={"pos": "adj", "krt": krt})) for w, f in _cells(forms.decline(spec))]
    return tuple(out)


def declension(spec: NominalSpec) -> tuple[tuple[str, Features], ...]:
    """Empty when the engine has no such table: danta in a gender it does not have."""
    try:
        return tuple(_cells(forms.decline(spec)))
    except Exception:
        return ()


def _cells(tables: list) -> Iterator[tuple[str, Features]]:
    for table in tables:
        for row in table.cells:
            for cell in row:
                for form in cell.forms:
                    if form.status in _GOOD:
                        yield normalize(form.text.slp1), form.features


@lru_cache(maxsize=20000)
def _cell(entry_id: str, key: str) -> tuple[tuple[str, str], ...]:
    e, f = entry(entry_id), Features.model_validate_json(key)
    if e is None:
        return ()
    made: list = []
    if e.verb and f.krt in FIXED:
        made = forms.nonfinite(e.verb.model_copy(update={"derived": f.derived or e.verb.derived}), f.krt)
    elif e.verb and f.krt:
        spec = forms.participle(e.verb.model_copy(update={"derived": f.derived or e.verb.derived}), f.krt)
        made = _declined(spec, f) if spec else []
    elif e.verb and f.lakara:
        made = forms.conjugate_cell(e.verb.model_copy(update={"derived": f.derived or e.verb.derived}), f.lakara, f.person, f.number,
                                    f.voice or "active", f.pada)
    elif e.nominal and f.case:
        made = _declined(e.nominal, f)
    elif f.pos == "ind":
        return ((standing(e), "usual"),)
    return tuple((normalize(m.text.slp1), m.status) for m in made)


def _declined(spec: NominalSpec, f: Features) -> list:
    return forms.decline_cell(spec, f.gender, f.case, f.number) if f.case and f.number else []


def cell(entry_id: str, features: Features) -> tuple[tuple[str, str], ...]:
    """Every form this word has in this place, with its status, the usual one first. Empty when the engine cannot say."""
    try:
        return _cell(entry_id, features.model_dump_json(exclude_none=True, exclude_defaults=True, exclude={"degree"}))
    except Exception:                              # one word the engine cannot make is no reason to fail the learner
        return ()


def permitted(entry_id: str, features: Features) -> list[str]:
    """The forms a learner may write here, the usual one first."""
    return list(dict.fromkeys(w for w, status in cell(entry_id, features) if status in _GOOD))


def same_meaning(a: str, b: str) -> bool:
    """Two entries whose main sense is given with the same word, both written or linked by us: jala and pAnIya."""
    x, y = entry(a), entry(b)
    if x is None or y is None or x.pos != y.pos or not x.senses or not y.senses:
        return False
    if not (b in x.synonyms or a in y.synonyms or x.senses[0].hi_by == y.senses[0].hi_by == "sanstok"):
        return False
    return bool(_terms(x.senses[0].en) & _terms(y.senses[0].en))


def _terms(gloss: str) -> set[str]:
    parts = (p.strip().lower() for p in gloss.replace(";", ",").replace("/", ",").split("(")[0].split(","))
    return {p.removeprefix("to ").removeprefix("a ").removeprefix("an ").removeprefix("the ") for p in parts if p}


def meaning(entry_id: str, lang: str) -> str:
    """A short gloss, or nothing."""
    e = entry(entry_id)
    if e is None or not e.senses:
        return ""
    said = e.senses[0].hi if lang == "hi" else e.senses[0].en
    return " ".join(re.sub(r"\([^)]*\)?", " ", said.split(";")[0]).split()).strip(" ,")      # "(than) better" is "better"

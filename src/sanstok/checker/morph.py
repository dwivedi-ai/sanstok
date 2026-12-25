"""Makes the form a word should have had. Every form offered in a correction comes from the form engine."""

from __future__ import annotations

from dataclasses import replace
from functools import lru_cache

from .. import dictionary, forms
from ..contracts import NominalSpec, VerbSpec
from .words import R


_OWN_FEMININE = frozenset({"tad", "yad", "kim", "tri", "catur"})


@lru_cache(maxsize=10_000)
def _entry_spec(entry: str) -> NominalSpec | None:
    found = dictionary.get(entry) if entry else None
    spec = found.nominal if found else None
    if spec and spec.pos in ("pron", "num") and spec.stem in _OWN_FEMININE:
        return spec.model_copy(update={"feminine": ""})      # with the stem given, the engine would make tAyAH and tisAraH
    return spec


def _specs(r: R) -> list[NominalSpec]:
    if r.krt and r.verb:
        try:
            verb = r.verb if r.verb.derived == r.derived else r.verb.model_copy(update={"derived": r.derived})
            return list(forms.participles(verb, r.krt))
        except Exception:                                    # a root or a word formation that the engine does not know
            return []
    spec = _entry_spec(r.entry)
    if spec is None and r.pos in ("name", "n", "adj") and r.gender:
        spec = NominalSpec(stem=r.lemma, pos="adj" if r.pos == "adj" else "n", genders=[r.gender])
    return [spec] if spec else []


def decline(r: R, *, gender: str | None = None, case: int | None = None, number: int | None = None) -> list[str]:
    """The word of this reading in another gender, case or number; the usual form first, none if it has no such form."""
    want = gender or r.gender or None, case or r.case, number or r.number
    out: list[str] = []
    for spec in _specs(r):
        if want[0] and want[0] not in spec.genders:
            if gender or not spec.genders or r.krt:
                continue
            want = spec.genders[0], *want[1:]                # read as masculine from a word list, neuter in the dictionary
        try:
            found = forms.decline_cell(spec, want[0], want[1], want[2])
        except Exception:
            continue
        out += [f.text.slp1 for f in found if f.status in ("usual", "permitted") and f.text.slp1 not in out]
    if r.lemma in ("asmad", "yuzmad"):                       # the full form can stand anywhere, me and te cannot
        out = [f for f in out if f not in ("me", "te", "mA", "tvA", "naH", "vaH", "nO", "vAm")] or out
    if r.members and out:
        return []                                            # a compound: its earlier members would be lost
    return out


def conjugate(r: R, *, person: int | None = None, number: int | None = None, lakara: str | None = None, voice: str | None = None,
              any_pada: bool = False) -> list[str]:
    """The verb of this reading in another person, number, tense or voice."""
    if r.verb is None:
        return []
    verb = r.verb if r.verb.derived == r.derived else r.verb.model_copy(update={"derived": r.derived})
    voice = voice or r.voice or "active"
    pada = None if any_pada or voice != "active" or voice != r.voice else (r.pada or None)
    try:
        found = forms.conjugate_cell(verb, lakara or r.lakara or "lat", person or r.person or 3, number or r.number or 1, voice, pada)
        if not found and pada:
            found = forms.conjugate_cell(verb, lakara or r.lakara or "lat", person or r.person or 3, number or r.number or 1, voice)
    except Exception:
        return []
    return [f.text.slp1 for f in found if f.status in ("usual", "permitted")] or [f.text.slp1 for f in found]


def nonfinite(verb: VerbSpec, krt: str) -> list[str]:
    try:
        return [f.text.slp1 for f in forms.nonfinite(verb, krt)]
    except Exception:
        return []


def participle(r: R, krt: str, gender: str, case: int, number: int) -> list[str]:
    if r.verb is None:
        return []
    verb = r.verb if r.verb.derived == r.derived else r.verb.model_copy(update={"derived": r.derived})
    out: list[str] = []
    try:
        for spec in forms.participles(verb, krt):
            out += [f.text.slp1 for f in forms.decline_cell(spec, gender, case, number) if f.text.slp1 not in out]
    except Exception:
        return out
    return out


def reform(text: str, r: R, *, gender: str | None = None, case: int | None = None, number: int | None = None) -> list[str]:
    """`decline` for a word of the text: the earlier members of a compound stay as they are."""
    if not r.members:
        return [f for f in decline(r, gender=gender, case=case, number=number) if f != text]
    last = replace(r, members=0)
    head = next((text[: -len(f)] for f in decline(last) if text.endswith(f)), None)
    if head is None:                                         # krIqANgaRam: the first vowel of aNgaRam has gone into the join
        head = next((text[: 1 - len(f)] for f in decline(last) if len(f) > 4 and text.endswith(f[1:])), None)
        return [head + f[1:] for f in decline(last, gender=gender, case=case, number=number) if head + f[1:] != text] if head else []
    return [head + f for f in decline(last, gender=gender, case=case, number=number) if head + f != text]

"""Every Sanskrit word of the lessons, answers included, against `sanstok.forms`, the program's own form maker.

`test_lessons.py` asks vidyut directly; this asks the tables the learner will see. A failure here means that a lesson, the
form maker or the word's description in lexicon.yaml is wrong. Not covered: whether the form is the right one in its sentence, and words joined to
their neighbours. The noun tables are independent of vidyut; the verb tables are made with it and then corrected.
"""

from __future__ import annotations

from functools import lru_cache

import sanskrit_words as sw
from sanstok import forms
from sanstok.contracts import NominalSpec, VerbSpec
from test_lessons import LESSONS, sanskrit, uses, word_ids

LAKARAS = ("lat", "lan", "lot", "vidhilin", "lrt", "lit")
DECLINED = ("ta", "tavat", "at", "ana", "ya_passive", "tavya", "aniya", "ya_gerundive")
NEVER_CHANGING = ("tva", "ya_absolutive", "tum")
BEFORE_A_CONSONANT = {"sa", "eza"}                 # saH and ezaH without their visarga: a joined form, in no table


def cells(tables) -> set[str]:
    return {sw.tidy(f.text.slp1) for t in tables for row in t.cells for cell in row for f in cell.forms}


@lru_cache(maxsize=None)
def made(entry: str) -> frozenset[str]:
    """All that `sanstok.forms` makes of one entry."""
    word, out = sw.lexicon()[entry], set()
    if "verb" in word:
        spec = VerbSpec(**word["verb"])
        for lakara in LAKARAS:
            for voice in ("active", "passive"):
                out |= cells(forms.conjugate(spec, lakara, voice))
        for krt in DECLINED:
            for stem in forms.participles(spec, krt):
                out |= cells(forms.decline(stem))
        for krt in NEVER_CHANGING:
            out |= {sw.tidy(f.text.slp1) for f in forms.nonfinite(spec, krt)}
    if "nominal" in word:
        kind = entry.split(".")[1]
        spec = NominalSpec(**{"pos": kind if kind in ("adj", "pron", "num", "name") else "n", **word["nominal"]})
        out |= cells(forms.decline(spec))
    return frozenset(out)


def word_of(entry: str) -> str:
    """`idam.pron.2` in lexicon.yaml only adds forms to `idam.pron`."""
    base = entry.rsplit(".", 1)[0]
    adds_forms = not sw.lexicon()[entry].keys() & {"verb", "nominal"}
    return base if adds_forms and entry.endswith(".2") and base in sw.lexicon() else entry


@word_ids
def test_our_own_tables_have_every_form(lid):
    everything = uses(frozenset(sw.lexicon()))
    missing = set()
    for word in {w for _, w in sanskrit(LESSONS[lid])} - BEFORE_A_CONSONANT:
        entries = {word_of(u.entry) for u in everything.get(word, ())}
        changing = {e for e in entries if sw.lexicon()[e].keys() & {"verb", "nominal"}}
        if changing == entries and entries and not any(word in made(e) for e in entries):
            missing.add((word, *sorted(entries)))
    assert not missing

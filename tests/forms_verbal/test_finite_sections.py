"""The finite forms that note 04 prints in its sections on voice, passive, derived verbs, prefixes and prohibition.

Not covered: denominatives (putrIyati) and the intensive without -ya- (boBavIti), which the engine does not make; the
sense that decides the voice, which only the `note` of a form can tell.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from sanstok.contracts import VerbSpec
from sanstok.forms import conjugate_cell, without_augment

from verb_boxes import one_nasal

ROWS = [line.split() for line in Path(__file__).with_name("note04_sections.txt").read_text().splitlines()
        if line and not line.startswith("#")]


def spec_of(verb: str) -> VerbSpec:
    path, _, derived = verb.partition("+")
    *prefixes, last = path.split("-")
    root, _, gana = last.partition(".")
    return VerbSpec(root=root, gana=int(gana), prefixes=prefixes, derived=derived)


@pytest.mark.parametrize("verb, tense, box, voice, wanted", ROWS, ids=lambda x: str(x))
def test_form(verb: str, tense: str, box: str, voice: str, wanted: str) -> None:
    person, number = (int(x) for x in box.split("."))
    if tense.startswith("mA."):
        given = without_augment(spec_of(verb), tense[3:], person, number)
    else:
        given = conjugate_cell(spec_of(verb), tense, person, number, voice)
    texts = [one_nasal(f.text.slp1) for f in given]
    forms = [one_nasal(w) for w in wanted.lstrip("~").split("/")]
    assert set(forms) <= set(texts)
    if not wanted.startswith("~"):
        assert texts[0] == forms[0]

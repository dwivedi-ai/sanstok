"""The 356 boxes the early engine got wrong (review "01_engine.md", Appendix A) must now be right."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from sanstok.contracts import NominalSpec
from sanstok.forms.nominal import comparative, decline_cell

from notes_tables import CASES, slp

REVIEW = Path(__file__).resolve().parents[2] / "docs/research_notes/Early code check/01_engine.md"
NUMBERS = {"sg": 1, "du": 2, "pl": 3}
AS_ADJECTIVE = {"tiryac", "vidvas", "pacat", "Bavat", "udac", "pratyac", "prAc", "tAdfS"}
KLASS = {"pacat": "at", "Bavat": "at"}

# The review itself says these four "errors" were correct variants (8.3.29); praDI has two schools.
ALSO_RIGHT = {"viS", "tviz", "lih", "druh", "samrAj", "parivrAj"}
TWO_SCHOOLS = {"praDI"}


def cells():
    for line in REVIEW.read_text(encoding="utf-8").splitlines():
        head = re.match(r"- \*\*(\S+) ([mfn])\.\*\* \(\d+\): (.*)", line)
        if head:
            for part in head[3].split("; "):
                where, right, wrong = re.fullmatch(r"(\S+) (\S+) → (\S+)", part).groups()
                case, number = where.split(".")
                yield slp(head[1]), head[2], CASES[case], NUMBERS[number], [slp(x) for x in right.split("/")], slp(wrong)


CELLS = list(cells())


def test_all_are_read():
    assert len(CELLS) == 356


@pytest.mark.parametrize("stem,gender,case,number,right,wrong", CELLS)
def test_repaired(stem, gender, case, number, right, wrong):
    spec = NominalSpec(stem=stem, pos="pron" if stem == "idam" else "adj" if stem in AS_ADJECTIVE else "n",
                       genders=[gender], klass=KLASS.get(stem, ""))
    ours = [f.text.slp1 for f in decline_cell(spec, gender, case, number)]
    assert set(right) <= set(ours)
    if stem not in ALSO_RIGHT | TWO_SCHOOLS:
        assert wrong not in ours


@pytest.mark.parametrize("stem,pos,gender,case,right,wrong", [
    ("eka", "num", "m", 4, "ekasmE", "ekAya"), ("eka", "num", "m", 5, "ekasmAt", "ekAt"), ("eka", "num", "n", 7, "ekasmin", "eke"),
    ("puMs", "n", "m", 1, "pumAn", "puMs")])
def test_named_in_the_review(stem, pos, gender, case, right, wrong):
    ours = [f.text.slp1 for f in decline_cell(NominalSpec(stem=stem, pos=pos, genders=[gender]), gender, case, 1)]
    assert ours == [right] and wrong not in ours


def test_comparative_of_guru_is_declined():
    spec = comparative(NominalSpec(stem="guru", pos="adj", genders=["m", "f", "n"]))[0]
    assert [decline_cell(spec, g, 1, 1)[0].text.slp1 for g in "mfn"] == ["garIyAn", "garIyasI", "garIyaH"]

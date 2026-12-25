"""Every paradigm printed in notes 03 and 08, box by box, optional forms included.

Not covered here: whether the *order* (usual first) is right, except where the note counts a corpus."""

from __future__ import annotations

from collections import defaultdict

import pytest

from sanstok.contracts import NominalSpec
from sanstok.forms.nominal import decline_cell

from notes_tables import CASES, Printed, everything, full_paradigms, numerals, principal_forms, pronouns, slp

BOXES = everything()

# The note prints only the plural of apsaras ("usually plural"); the word has the other numbers too.
PLURAL_ONLY_IN_NOTE = {"apsaras"}

# Correct forms that we give beyond the ones a table prints, and where they come from.
MORE = {
    "praDI": "the note prints the two schools as two tables; we give both, the first as usual",
    "vaDU": "vaDvam, in older verse, note 03", "lakzmI": "lakzmI without -H, 90 times in the corpus, note 03 section 9",
    "pati": "regular forms of the epics, note 03 section 3",
    "uSanas": "uSanAH, in texts against 7.1.94, note 03 section 9",
    "asmad": "mattaH, 5.4.44", "yuzmad": "tvattaH, 5.4.44",
    "catur": "caturRRAm, 8.4.46",
    "zaz": "zawtsu, 8.3.29", "samrAj": "8.3.29", "parivrAj": "8.3.29", "viS": "8.3.29", "tviz": "8.3.29",
    "lih": "8.3.29", "druh": "8.3.29", "niSA": "8.3.29",
}


def found(box: Printed) -> list[str]:
    genders = [box.gender]
    spec = NominalSpec(stem=box.stem, pos=box.spec["pos"], genders=genders, klass=box.spec.get("klass", ""))
    return [form.text.slp1 for form in decline_cell(spec, box.gender, box.case, box.number)]


def test_the_notes_are_read_completely():
    assert (len(full_paradigms()), len(principal_forms()), len(pronouns()), len(numerals())) == (2520, 288, 819, 126)
    # Empty boxes: apsaras as above, and ap "water", which really has no singular or dual.
    assert {box.stem for box in full_paradigms() if not box.forms} == PLURAL_ONLY_IN_NOTE | {"ap"}


def by_table() -> dict[str, list[Printed]]:
    tables = defaultdict(list)
    for box in BOXES:
        tables[f"{box.table} {box.gender}"].append(box)
    return tables


TABLES = by_table()


@pytest.mark.parametrize("name", TABLES)
def test_printed_table(name):
    missing, unexpected = [], []
    for box in TABLES[name]:
        if not box.forms and box.stem in PLURAL_ONLY_IN_NOTE:
            continue
        ours = found(box)
        missing += [(box.case, box.number, form, ours) for form in box.forms - set(ours)]
        if box.stem not in MORE:
            unexpected += [(box.case, box.number, form) for form in set(ours) - box.forms]
    assert not missing
    assert not unexpected


# Note 03 section 9: the forms real texts prefer. (stem, pos, gender, case, number, usual form)
PREFERRED = [
    ("mati", "n", "f", "D", 1, "mataye"), ("mati", "n", "f", "L", 1, "matO"), ("SrI", "n", "f", "L", 1, "SriyAm"),
    ("BU", "n", "f", "L", 1, "Buvi"), ("strI", "n", "f", "A", 1, "striyam"), ("lakzmI", "n", "f", "N", 1, "lakzmIH"),
    ("nf", "n", "m", "G", 3, "nfRAm"), ("nAman", "n", "n", "L", 1, "nAmni"), ("nAman", "n", "n", "N", 2, "nAmanI"),
    ("ahan", "n", "n", "L", 1, "ahani"), ("akzi", "n", "n", "L", 1, "akzRi"), ("mahiman", "n", "m", "L", 1, "mahimni"),
    ("pUrva", "pron", "m", "N", 3, "pUrve"), ("pUrva", "pron", "m", "Ab", 1, "pUrvAt"), ("pUrva", "pron", "m", "L", 1, "pUrve"),
    ("apara", "pron", "m", "Ab", 1, "aparasmAt"), ("uttara", "pron", "m", "N", 3, "uttarAH"), ("sva", "pron", "m", "L", 1, "sve"),
    ("asmad", "pron", None, "A", 1, "mAm"), ("anya", "pron", "n", "N", 1, "anyat"),
]


@pytest.mark.parametrize("stem,pos,gender,case,number,usual", PREFERRED)
def test_usual_form_comes_first(stem, pos, gender, case, number, usual):
    spec = NominalSpec(stem=stem, pos=pos, genders=[gender or "m"])
    forms = decline_cell(spec, gender, CASES[case], number)
    assert (forms[0].text.slp1, forms[0].status) == (usual, "usual")


def test_slp_reading_of_the_notes():
    assert slp("nṝṇām") == "nFRAm"

"""Stage C teaches numbers up to a thousand (C24) and comparison (C22). Entries describe neither, so the word tests only
know such a word if it is listed. Here the tables of both lessons are read and made again with the program.
"""

from __future__ import annotations

import re

from lesson_files import slp1
from test_lessons import LESSONS, texts

from sanstok import forms
from sanstok.contracts import NominalSpec
from sanstok.sandhi import cardinal, ordinal

CELL = r"\*\*([^*]+)\*\*"


def english(lid: str) -> str:
    return "\n".join(pair["en"] for step in LESSONS[lid]["steps"] if step["kind"] == "explain" for pair in texts(step))


def first_form(stem: str) -> str:
    """The subject form of a number: viMSatiH, triMSat, Satam, ekAdaSa."""
    if stem.endswith("an"):
        return stem[:-1]
    return stem + ("H" if stem.endswith("i") else "m" if stem.endswith("a") else "")


def masculine(spec) -> set[str]:
    return {f.text.slp1 for table in forms.decline(spec) for row in table.cells for cell in row
            if (cell.features.case, cell.features.number, cell.features.gender) == (1, 1, "m") for f in cell.forms}


def test_numbers_of_c24():
    rows = re.findall(r"\| (\d+) \| " + CELL, english("C24"))
    assert len(rows) >= 29
    wrong = {(n, word) for n, word in rows if slp1(word) not in {first_form(x.stem) for x in cardinal(int(n))}}
    assert not wrong


def test_ordinals_of_c24():
    listed = re.search(r"### First, second, third\n(.*?)\.", english("C24"))[1]
    words = [slp1(w) for w in re.findall(CELL, listed)]
    assert len(words) == 10
    assert not [w for n, w in enumerate(words, 1) if w not in {x.stem + "H" for x in ordinal(n)}]


def test_comparison_of_c22():
    seen = 0
    for base, more, most in re.findall(r"\| \*\*(.+?)\*\* = [^|]+\| ([^|]+) \| ([^|]+) \|", english("C22")):
        word = NominalSpec(stem=slp1(base).removesuffix("H"), genders=["m", "f", "n"], pos="adj")
        for cell, make, regular in ((more, forms.comparative, "taraH"), (most, forms.superlative, "tamaH")):
            made = {word.stem + regular}
            for spec in make(word):
                made |= masculine(spec)
            words = {slp1(w) for w in re.findall(CELL, cell)}
            assert len(words) == 2 and words <= made, (base, words - made)
            seen += 1
    assert seen == 4

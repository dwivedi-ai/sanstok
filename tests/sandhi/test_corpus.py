"""Real sentences: the Digital Corpus of Sanskrit (O. Hellwig, CC BY 4.0) gives each text line and its separate words.

Only sentences whose separate words were entered by hand are used. A sentence passes when the printed line is one of
the results `join` permits at every seam. About one in twenty does not: Vedic sound changes, verse licence, and slips
in the corpus. The test is skipped where the download is absent.
"""

import random
import re
import zipfile
from pathlib import Path

import pytest

from sanstok.sandhi.joining import all_edits, prepare
from sanstok.sandhi.shapes import NONE, Edit
from sanstok.text import normalize, to_slp1

ARCHIVE = Path(__file__).parents[2] / "data/sources/dcs/conllu.zip"


def sentences(chapters):
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = [n for n in archive.namelist() if n.endswith(".conllu")]
        for name in random.Random(1).sample(names, chapters):
            for block in archive.read(name).decode("utf-8").split("\n\n"):
                text = re.search(r"^# text = (.+)$", block, re.M)
                rows = [line.split("\t") for line in block.splitlines() if re.match(r"\d+\t", line)]
                words = [re.search(r"Unsandhied=([^|]+)", r[-1]) for r in rows]
                if text and rows and all(words) and "Reconstructed" not in block and "_" not in text[1]:
                    yield text[1], [to_slp1(w[1], "iast").strip("' ") for w in words], ["Case=Cpd" in r[5] for r in rows]


def bare(text):
    return re.sub("[ '~]", "", text)


def choices(word, flags, following, member):
    marks = [flags, *([flags | {"dual"}] if word[-1] in "IUe" else []), *([flags | {"r_final"}] if word.endswith("aH") else [])]
    begins = (NONE, frozenset({"has_A"})) if word[-1] in "aA" and following[0] in "eoa" else (NONE,)
    yield Edit(0, "", 0, ())                                         # left apart, which the writer may always do
    for f in marks:
        for b in begins:
            yield from all_edits(word, following, "compound" if member else "sentence", f, b)


def is_permitted(line, words, members):
    ready = [prepare(w) for w in words]
    states = {(0, 0)}                                                # read so far, letters of the next word used up
    for (word, flags), (following, _), member in zip(ready, ready[1:], members, strict=False):
        reached = set()
        for e in choices(word, flags, following, member):
            for at, used in states:
                piece = bare(word[used : len(word) - e.drop_a] + e.mid)
                if used <= len(word) - e.drop_a and line.startswith(piece, at):
                    reached.add((at + len(piece), e.drop_b))
        states = reached
    last = ready[-1][0]
    return any(line[at:] == bare(last[used:]) for at, used in states)


@pytest.mark.skipif(not ARCHIVE.exists(), reason="the DCS download is not here")
def test_printed_sentences_are_permitted():
    total = good = 0
    for text, words, members in sentences(500):
        if not all(words):
            continue
        total += 1
        line = to_slp1(text, "iast")
        good += any(is_permitted(bare(form), words, members) for form in (line, normalize(line)))
    assert total > 3000
    assert good / total > 0.93, (good, total)

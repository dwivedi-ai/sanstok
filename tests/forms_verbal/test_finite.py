"""Finite forms against the paradigms printed in note 04 (Whitney, Kale, Siddhanta-kaumudi, Kashika)."""

from __future__ import annotations

import pytest

from sanstok.forms import finite

from verb_boxes import HERE, boxes, one_nasal

BOXES = list(boxes(HERE / "note04_forms.txt"))

# Whitney's ajIjanata is atmanepada; 1.3.86 allows the causative of jan only the parasmaipada.
REFUSED = {("jan", "causative", "lun", "A")}

# The note prints one correct form here; we put another correct one first.
OTHER_FIRST = {
    ("sf", "lat"): "DAvati only of running (Kashika 7.3.78); otherwise sarati",
    ("kaT", "lit"): "note 04 §3 itself finds -AmAsa commoner than -AMcakAra",
    ("dfS", "lun"): "the Digital Corpus of Sanskrit has adrAkzIt 110 times, adarSat once",
}


def test_enough_paradigms():
    assert len(BOXES) > 760


@pytest.mark.parametrize("box", BOXES, ids=str)
def test_note_04_paradigm(box):
    found = finite.conjugate_cell(box.spec, box.lakara, box.person, box.number, box.voice, box.pada)
    texts = [one_nasal(f.text.slp1) for f in found]
    wanted = [one_nasal(w) for w in box.wanted]
    if (box.spec.root, box.spec.derived, box.lakara, box.pada) in REFUSED:
        assert all(f.status == "rare" for f in found)
        return
    assert set(wanted) <= set(texts)
    if (box.spec.root, box.lakara) not in OTHER_FIRST:
        assert texts[0] == wanted[0], "the note's first form should come first"

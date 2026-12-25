"""Participles, gerundives, absolutives, infinitives and verbal nouns against the forms printed in note 05."""

from __future__ import annotations

import pytest

from sanstok.contracts import VerbSpec
from sanstok.forms import krdanta as nf

from verb_boxes import HERE, one_nasal, slp, verb


def _lines():
    for number, line in enumerate((HERE / "note05_forms.txt").read_text().splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            head, krt, stems = line.split()
            yield pytest.param(verb(head), krt, [one_nasal(slp(s)) for s in stems.split("/")], id=f"{number}:{head}.{krt}")


FORMS = list(_lines())

# (root, class, krt, form): the note prints it, but as a second or special form.
# "DCS 83:38" counts participles in the Digital Corpus of Sanskrit: our first form against the note's.
OTHER_FIRST = {
    ("muh", 4, "ta"): "mUQa and mugDa differ in sense; DCS 711:199",
    ("kzuB", 4, "ta"): "kzubDa is taught for the churning stick, otherwise kzuBita (Kashika 7.2.18); DCS 83:38",
    ("div", 4, "ta"): "dyUta of gambling, otherwise dyUna (Kashika 8.2.49)",
    ("SyE", 1, "ta"): "SIna of congealed fat, SIta of cold, otherwise SyAna (Kashika 6.1.24)",
    ("aYc", 1, "ta"): "aYcita 'honoured' (7.2.53) is the common word; DCS 34:0",
    ("trE", 1, "ta"): "both right (8.2.56); DCS trAta 24:0",
    ("GrA", 1, "ta"): "both right (8.2.56); DCS GrAta 13:0",
    ("hrI", 3, "ta"): "both right (8.2.56); DCS hrIta 16:0",
    ("Bid", 7, "ta"): "Bitta only as a noun, 'fragment' (8.2.59)",
    ("f", 1, "ta"): "fRa only as a noun, 'debt' (8.2.60)",
    ("Ir", 2, "ta"): "IrRa stands only in Whitney's list; DCS Irita 372:0",
    ("car", 1, "ta"): "cIrRa of vows; DCS carita 224:70",
    ("nam", 1, "ya_absolutive"): "both right (6.4.38); DCS praRamya 524:0",
    ("pac", 1, "ya_gerundive"): "pAkya by 7.3.52, pAcya by 7.3.65; DCS pAcya 136:0",
    ("vac", 2, "ya_gerundive"): "vAkya means 'sentence' (7.3.67); DCS vAcya 388:0",
    ("dA", 3, "ta"): "pratta by 7.4.47; the verse in the Kashika there allows pradatta, DCS pradatta 36, pratta 9",
    ("pF", 3, "ta"): "pUrta by 8.2.57, but note 05 also lists pUrRa, and texts have only that: DCS pUrRa 87, saMpUrRa 32, pUrta 0",
    ("plu", 1, "ya_gerundive"): "AplAvya 'one who bathes' is a special form of 3.4.68",
}


def test_enough_forms():
    assert len(FORMS) > 250


@pytest.mark.parametrize(("spec", "krt", "wanted"), FORMS)
def test_note_05_form(spec, krt, wanted):
    texts = [one_nasal(f.text.slp1) for f in nf.nonfinite(spec, krt)]
    assert set(wanted) <= set(texts)
    if (spec.root, spec.gana, krt) not in OTHER_FIRST:
        assert texts[0] == wanted[0], "the note's first form should come first"

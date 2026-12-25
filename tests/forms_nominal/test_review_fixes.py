"""Faults found in the coordinator's review."""

import pytest

from sanstok.contracts import NominalSpec
from sanstok.forms.nominal import decline_cell


def _cell(stem, gender, case, number, pos="n"):
    return decline_cell(NominalSpec(stem=stem, pos=pos, genders=[gender]), gender, case, number)


@pytest.mark.parametrize("strong, weak", [("SreyaMs", "Sreyas"), ("garIyAMs", "garIyas"), ("vidvaMs", "vidvas")])
def test_strong_spelling_of_a_stem_gives_the_same_table(strong, weak):
    for case in range(1, 9):
        for number in (1, 2, 3):
            assert ([f.text.slp1 for f in _cell(strong, "m", case, number, "adj")]
                    == [f.text.slp1 for f in _cell(weak, "m", case, number, "adj")])


@pytest.mark.parametrize("case, first, second", [(3, "patyA", "patinA"), (4, "patye", "pataye"),
                                                 (5, "patyuH", "pateH"), (6, "patyuH", "pateH")])
def test_pati_alone_prefers_the_form_of_the_grammar(case, first, second):
    """1.4.8; note 03: texts also use the regular forms."""
    forms = _cell("pati", "m", case, 1)
    assert [(f.text.slp1, f.status) for f in forms] == [(first, "usual"), (second, "permitted")]
    assert forms[1].note


@pytest.mark.parametrize("stem, feminine, cells", [
    ("tad", "tA", {(1, 1): "sA", (4, 1): "tasyE", (6, 3): "tAsAm"}),
    ("yad", "yA", {(1, 1): "yA", (4, 1): "yasyE", (6, 3): "yAsAm"}),
    ("kim", "kA", {(1, 1): "kA", (4, 1): "kasyE", (6, 3): "kAsAm"}),
    ("idam", "iyam", {(1, 1): "iyam", (4, 1): "asyE", (6, 3): "AsAm"})])
def test_a_pronoun_keeps_its_own_feminine_table(stem, feminine, cells):
    """Note 03, pronoun tables. A dictionary that names the feminine must not turn tAsAm into tAnAm."""
    spec = NominalSpec(stem=stem, pos="pron", genders=["m", "f", "n"], feminine=feminine)
    assert {at: decline_cell(spec, "f", *at)[0].text.slp1 for at in cells} == cells


@pytest.mark.parametrize("pos", ["n", "adj"])
@pytest.mark.parametrize("gender", ["m", "f", "n"])
def test_nouns_with_a_short_stem_never_crash(gender, pos):
    """danta, pAda and five more have no feminine in short -a; asking for one used to raise a TypeError."""
    from sanstok.forms import decline
    from sanstok.forms.nominal.special_nouns import SHORT_STEMS
    for stem in SHORT_STEMS:
        decline(NominalSpec(stem=stem, pos=pos, genders=[gender]))

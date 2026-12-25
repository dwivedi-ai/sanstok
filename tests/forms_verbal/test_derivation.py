"""`explain`: the steps end in the form and name the rules that notes 04 and 05 name for it.

Not covered: that every step is told in the order a commentator would choose. The order is Vidyut's.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pytest

import sanstok.forms
from sanstok import forms
from sanstok.contracts import Features

from test_one_click import entry, filled

V = Features(pos="v", person=3, number=1, voice="active")


def of(**more) -> Features:
    return V.model_copy(update=more)


# word, features, the form, sutras that notes 04 and 05 or the Kashika give for it
CASES = [
    ("gam.1", of(lakara="lat"), "gacCati", {"3.1.68", "7.3.77", "6.1.73"}),
    ("gam.1", of(lakara="lan"), "agacCat", {"6.4.71"}),
    ("gam.1", of(lakara="lrt"), "gamizyati", {"3.1.33", "7.2.58", "8.3.59"}),
    ("gam.1", of(lakara="lot", person=2), "gacCa", {"6.4.105"}),
    ("gam.1", of(lakara="lit"), "jagAma", {"6.1.8", "7.2.116"}),
    ("kf.8", of(lakara="vidhilin"), "kuryAt", {"3.4.103", "6.4.110", "6.4.109"}),
    ("kf.8", of(lakara="lat", voice="passive"), "kriyate", {"3.1.67", "7.4.28"}),
    ("kf.8", of(lakara="lun"), "akArzIt", {"3.1.44", "7.2.1"}),
    ("dA.3", of(lakara="lat", voice="passive"), "dIyate", {"6.4.66"}),
    ("pra-nam.1", of(lakara="lat"), "praRamati", {"8.4.14"}),
    ("han.2", of(lakara="lat", derived="causative"), "GAtayati", {"3.1.26", "7.3.32", "7.3.54"}),
    ("sTA.1", of(lakara="lat", derived="causative"), "sTApayati", {"7.3.36"}),
    ("dA.3", of(lakara="lat", derived="desiderative"), "ditsati", {"3.1.7", "7.4.54"}),
    ("gam.1", Features(pos="adj", krt="ta"), "gata", {"3.2.102", "6.4.37"}),
    ("yaj.1", Features(pos="adj", krt="ta"), "izwa", {"6.1.15", "8.2.36"}),
    ("laB.1", Features(pos="adj", krt="ana"), "laBamAna", {"3.2.124", "7.2.82"}),
    ("kf.8", Features(pos="adj", krt="ya_passive"), "kriyamARa", {"3.1.67", "3.2.124"}),
    ("A-gam.1", Features(pos="ind", krt="ya_absolutive"), "Agatya", {"7.1.37", "6.4.38", "6.1.71"}),
    ("upa-gam.1", Features(pos="ind", krt="ya_absolutive"), "upagamya", {"7.1.37"}),
    ("vi-ji.1", Features(pos="ind", krt="ya_absolutive"), "vijitya", {"7.1.37", "6.1.71"}),
    ("cakz.2", Features(pos="ind", krt="tum"), "KyAtum", {"2.4.54"}),
    ("kf.8", Features(pos="n", derived="desiderative"), "cikIrzA", {"3.1.7", "3.3.102"}),
    ("kf.8", Features(pos="adj", derived="desiderative"), "cikIrzu", {"3.2.168"}),
    ("gam.1", Features(pos="adj", krt="ta", gender="f", case=2, number=1), "gatAm", {"6.4.37", "4.1.4"}),
    ("pra-vac.2", of(lakara="lit", number=3), "procuH", {"6.1.15"}),
]


@pytest.mark.parametrize("name, features, text, rules", CASES, ids=[c[2] for c in CASES])
def test_known_derivation(name, features, text, rules):
    found = forms.explain(entry(name), features)
    assert found.form.text.slp1 == text
    assert found.steps[-1].after.slp1 == text
    assert rules <= {s.rule.id for s in found.steps if s.rule}
    assert filled(found.simple) and all(filled(m) for _, m in found.parts) and all(filled(s.say) for s in found.steps)
    assert not re.search(r"[~\\^]", " ".join(s.after.slp1 for s in found.steps)), "marks of the Dhatupatha must not show"


def test_building_blocks():
    parts = forms.explain(entry("gam.1"), of(lakara="lat")).parts
    assert [p.slp1 for p, _ in parts] == ["gam", "a", "ti"]
    assert parts[-1][1].en == "“he, she, it”"


def test_another_permitted_form():
    word = entry("A-gam.1")
    assert forms.explain(word, Features(pos="ind", krt="ya_absolutive"), "Agatya").steps[-1].after.slp1 == "Agatya"
    with pytest.raises(ValueError):
        forms.explain(word, Features(pos="ind", krt="ya_absolutive"), "gatvA")


def test_form_of_a_second_stem():
    """nud has nunna and nutta (8.2.56); a word of the second stem is explained from that stem."""
    asked = Features(pos="adj", krt="ta", gender="m", case=2, number=1)
    found = forms.explain(entry("nud.6"), asked, "nuttam")
    assert found.steps[-1].after.slp1 == "nuttam" and found.form.text.slp1 == "nuttam"


@pytest.mark.parametrize("name", ["paW.1", "vi-A-cakz.2", "alam-kf.8", "vas.1", "Bid.7", "i.2", "parA-ay.1"])
def test_every_finite_form_can_be_explained(name):
    word = entry(name)
    for lakara in ("lat", "lan", "lrt", "lot", "vidhilin", "lit", "lut", "lun", "lrn", "ashirlin"):
        for person in (1, 2, 3):
            for number in (1, 2, 3):
                for form in forms.conjugate_cell(word.verb, lakara, person, number):
                    assert forms.explain(word, form.features, form.text.slp1).steps[-1].after == form.text


def test_words_for_the_rules():
    path = Path(sanstok.forms.__file__).with_name("rule_words.tsv")
    rows = list(csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"))
    assert len({r["rule"] for r in rows}) == len(rows) > 450
    for r in rows:
        assert re.fullmatch(r"[1-8]\.[1-4]\.\d+", r["rule"])
        assert r["kind"] in {"mark", "stem", "sound", "drop", "ending", "copy", "optative", "nasal", "final", "hide", "skip"}
        assert r["hi"] and r["en"]
        assert not re.search("[a-zA-Z]", r["hi"]) and not re.search("[ऀ-ॿ]", r["en"]), r["rule"]


def test_the_name_of_a_pattern_is_not_given_as_the_meaning():
    """drazwum is "to see"; "to do" is only the name of the pattern."""
    seeing = forms.explain(entry("dfS.1"), Features(pos="ind", krt="tum")).simple
    assert "means" not in seeing.en and "Its pattern is “to do”" in seeing.en and "साँचा" in seeing.hi
    assert "means “to do”" in forms.explain(entry("kf.8"), Features(pos="ind", krt="tum")).simple.en

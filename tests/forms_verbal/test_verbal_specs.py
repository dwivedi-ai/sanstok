"""Verbs with the spec that the dictionary hands over: root spelling, prefixes and voices together.

Each row gives its source: a sutra, or tokens in the Digital Corpus of Sanskrit (DCS).
"""

from __future__ import annotations

import pytest

from sanstok import forms
from sanstok.contracts import VerbSpec
from sanstok.forms import finite


def spec(root: str, gana: int, *prefixes: str, upadesha: str = "", padas: tuple[str, ...] = (), derived: str = "") -> VerbSpec:
    return VerbSpec(root=root, gana=gana, prefixes=list(prefixes), upadesha=upadesha, padas=list(padas), derived=derived)


HFZ = {"upadesha": "hfza~", "padas": ("P",)}
YAM = {"upadesha": "ya\\ma~"}
SAS = {"upadesha": "SAsu~"}

FIRST_STEM = [
    (spec("hfz", 4, **HFZ), "ta", "hfzwa", "7.2.29; DCS 238"),
    (spec("hfz", 4, "pra", **HFZ), "tavat", "prahfzwavat", "7.2.29; DCS prahfzwa 112"),
    (spec("yam", 1, "ud", **YAM), "ta", "udyata", "DCS 1050; Vidyut has udata"),
    (spec("yam", 1, "sam", **YAM), "ta", "saMyata", "DCS 409; Vidyut has samata"),
    (spec("yam", 1, "ud", **YAM), "ya_absolutive", "udyamya", "6.4.38; DCS 180"),
    (spec("yam", 1, "sam", "ud", **YAM), "tavat", "samudyatavat", "as udyata"),
    (spec("yam", 1, "ni", **YAM), "ta", "niyata", "no consonant before the y: nothing was lost"),
    (spec("pF", 3), "ta", "pUrRa", "7.2.27; DCS 87"),
    (spec("pF", 3, "sam"), "ta", "saMpUrRa", "7.2.27; DCS 32"),
    (spec("stamB", 1), "ta", "stabDa", "7.2.15; DCS 19"),
    (spec("SAs", 2, **SAS), "ta", "Sizwa", "6.4.34; DCS 72"),
    (spec("SAs", 2, "anu", **SAS), "ta", "anuSizwa", "6.4.34"),
    (spec("f", 1, "sam", derived="causative"), "ya_absolutive", "samarpya", "6.4.56; DCS 17"),
    (spec("Sam", 1, "ni", derived="causative"), "ya_absolutive", "niSamya", "DCS 342"),
    (spec("gam", 1, "ava", derived="causative"), "ya_absolutive", "avagamayya", "6.4.56: after a light syllable -ay- stays"),
    (spec("Cad", 10), "tva", "CAdayitvA", "3.1.25"),
    (spec("vaYc", 10, padas=("A",)), "ta", "vaYcita", "3.1.25; DCS 97, vakta 0"),
    (spec("siD", 1, "ni", upadesha="ziDa~"), "ta", "nizidDa", "7.2.15; DCS 47, niziDita 0"),
    (spec("siD", 1, "prati", upadesha="ziDa~"), "tum", "pratizedDum", "7.2.44; DCS nizedDum 2, nizeDitum 0"),
    (spec("dA", 3, "pra"), "ta", "pradatta", "7.4.47, verse in the Kashika; DCS 36, pratta 9"),
    (spec("dA", 3, "A"), "ta", "Atta", "7.4.47: the verse does not name A-"),
    (spec("sf", 1, "nis"), "ya_absolutive", "niHsftya", "8.3.36; DCS 17, nissftya 0"),
]


@pytest.mark.parametrize(("verb", "krt", "stem", "source"), FIRST_STEM, ids=lambda x: x if isinstance(x, str) else "")
def test_first_stem(verb, krt, stem, source):
    assert forms.nonfinite(verb, krt)[0].text.slp1 == stem, source


def first(verb: VerbSpec, lakara: str, person: int = 3, number: int = 1, pada: str = "P") -> str:
    return finite.conjugate_cell(verb, lakara, person, number, "active", pada)[0].text.slp1


FIRST_FORM = [
    (spec("mf", 6, upadesha="mf\\N", padas=("A",)), "lat", 1, "A", "mriyate", "1.3.61"),
    (spec("mf", 6, upadesha="mf\\N", padas=("A",)), "lit", 1, "P", "mamAra", "1.3.61: atmanepada only in lun, ashirlin and the present; DCS 59"),
    (spec("mf", 6, upadesha="mf\\N", padas=("A",)), "lrt", 1, "P", "marizyati", "1.3.61"),
    (spec("SAs", 2, "anu", **SAS), "lat", 1, "P", "anuSAsti", "DCS 16; SAsu~\\ with A- is another root"),
    (spec("SAs", 2, "anu", **SAS), "lan", 1, "P", "anvaSAt", "DCS 21"),
    (spec("Cad", 10, "pra"), "lat", 1, "P", "pracCAdayati", "3.1.25"),
    (spec("Cad", 10, "pra"), "lan", 1, "P", "prAcCAdayat", "3.1.25; DCS"),
    (spec("mantr", 10, "A"), "lat", 1, "A", "Amantrayate", "gana sutra: roots of class 10 with ~\\ are atmanepada; DCS Amantraye 11"),
    (spec("sf", 1, "nis"), "lat", 1, "P", "niHsarati", "8.3.36; DCS 7, nissarati 0"),
    (spec("Bram", 1), "lat", 1, "P", "Bramati", "3.1.68; DCS 39 against BrAmyati 8"),
    (spec("Bram", 4), "lat", 1, "P", "BrAmyati", "7.3.74"),
    (spec("pat", 10), "lit", 1, "P", "pAtayAmAsa", "3.1.25, 3.1.35; DCS 99, patAmAsa 0"),
    (spec("iz", 4, "pra", upadesha="iza~"), "lit", 3, "P", "prezuH", "6.1.87; Vidyut has prayizuH"),
    (spec("iz", 6, "pra", derived="causative"), "lit", 1, "P", "prezayAmAsa", "6.1.94; DCS prezayAmAsa"),
    (spec("vac", 2, "sam", "pra"), "lit", 3, "P", "saMprocuH", "6.1.87; Vidyut has saMpravucuH"),
]


@pytest.mark.parametrize(("verb", "lakara", "number", "pada", "form", "source"), FIRST_FORM, ids=lambda x: x if isinstance(x, str) else "")
def test_first_form(verb, lakara, number, pada, form, source):
    assert first(verb, lakara, number=number, pada=pada) == form, source


@pytest.mark.parametrize("prefix", ["A", "aBi", "ni", "sam"])
def test_mantrayate_has_no_parasmaipada(prefix):
    tables = forms.conjugate(spec("mantr", 10, prefix), "lat", "active")
    assert all("ay" in form.text.slp1 for table in tables for row in table.cells for cell in row for form in cell.forms)


@pytest.mark.parametrize(("root", "prefix", "usual"), [("nI", "upa", "P"), ("yam", "ud", "P"), ("yam", "sam", "P")])
def test_voice_people_use_comes_first(root, prefix, usual):
    """DCS upAnayat 44:10, udyacCet 8:0, saMyacCa 23:1 against the forms in -te."""
    tables = forms.conjugate(spec(root, 1, prefix), "lat", "active")
    assert f".{usual}." in tables[0].id


def test_exact_root_spelling_wins():
    """SAsu~ "teach" and SAsu~\\ "wish" (with A-) share a plain spelling."""
    assert finite.verb_of(spec("SAs", 2, **SAS)).root.upadesha == "SAsu~"
    assert finite.verb_of(spec("SAs", 2, "A", upadesha="SAsu~\\")).root.upadesha == "SAsu~\\"


@pytest.mark.parametrize(("root", "gana"), [("f", 1), ("stamB", 1), ("vft", 1), ("pracC", 6)])
def test_absolutive_drops_ay_after_a_heavy_syllable(root, gana):
    """6.4.56 keeps it only after a light one: gamayya."""
    found = forms.nonfinite(spec(root, gana, "sam", derived="causative"), "ya_absolutive")
    assert found and not [f.text.slp1 for f in found if f.text.slp1.endswith("ayya")]


def test_long_vowel_when_bhram_takes_ya():
    """7.3.74; DCS BrAmyati and its like 29, Bramyati 0. The passive keeps the short vowel."""
    bhram = spec("Bram", 1)
    assert [f.text.slp1 for f in finite.conjugate_cell(bhram, "lat", 3, 1)] == ["Bramati", "BrAmyati"]
    assert [f.text.slp1 for f in finite.conjugate_cell(bhram, "lat", 3, 1, "passive")] == ["Bramyate"]
    assert "BrAmyat" in [f.text.slp1 for f in forms.nonfinite(bhram, "at")]


def test_passive_of_class_ten_keeps_the_whole_stem():
    """vaYcyate from vaYcayate; vacyate would come from the root without -ay-. DCS vaYcyate 8, vacyate 0."""
    assert finite.conjugate_cell(spec("vaYc", 10), "lat", 3, 1, "passive")[0].text.slp1 == "vaYcyate"

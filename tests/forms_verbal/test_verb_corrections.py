"""Places where Vidyut alone goes wrong or puts a rare form first. Each row names the source of the expected form."""

from __future__ import annotations

import pytest

from sanstok.forms import conjugate_cell, nonfinite, without_augment

from verb_boxes import one_nasal, verb

FINITE = [
    ("pra-vac.2", "lit", 3, 3, "active", "procuH", "6.1.87; Digital Corpus of Sanskrit"),
    ("SI.2", "lun", 3, 1, "impersonal", "aSAyi", "Kashika 3.1.66"),
    ("vas.1", "lan", 3, 1, "impersonal", "Ozyata", "6.4.72"),
    ("pra-nam.1", "lit", 3, 1, "active", "praRanAma", "8.4.14; Digital Corpus of Sanskrit"),
    ("upa-laB.1", "lat", 3, 1, "passive", "upalaByate", "Digital Corpus of Sanskrit, 243 times; upalamByate never"),
    ("alam-kf.8", "lan", 3, 1, "active", "alamakarot", "1.4.64, 6.4.71: the augment stands before the root"),
    ("puras-kf.8", "lan", 3, 1, "active", "puro'karot", "1.4.67, 6.4.71"),
    ("dfS.1", "lat", 3, 1, "active", "paSyati", "7.3.78"),
    ("vid.2", "lat", 3, 1, "active", "vetti", "note 04 §1; veda is the second choice, 3.4.83"),
]
MADE = [
    ("pra-vas.1", "ta", "prozita", "6.1.15, 6.1.87"),
    ("A-cakz.2", "tum", "AKyAtum", "Kashika 2.4.54"),
    ("kram.1", "at", "krAmat", "7.3.76"),
    ("A-laB.1", "ya_absolutive", "AlaBya", "Digital Corpus of Sanskrit"),
    ("mA.2", "ta", "mita", "7.4.40"),
    ("pUr.10", "ta", "pUrRa", "7.2.27"),
]


@pytest.mark.parametrize("name, tense, person, number, voice, wanted, source", FINITE)
def test_finite(name, tense, person, number, voice, wanted, source):
    assert conjugate_cell(verb(name), tense, person, number, voice)[0].text.slp1 == wanted, source


@pytest.mark.parametrize("name, krt, wanted, source", MADE)
def test_made_from_root(name, krt, wanted, source):
    assert nonfinite(verb(name), krt)[0].text.slp1 == wanted, source


def test_wrong_forms_are_gone():
    """Vidyut's own answers that the sources above contradict."""
    given = {f.text.slp1 for name, tense, p, n, voice, *_ in FINITE for f in conjugate_cell(verb(name), tense, p, n, voice)}
    assert not given & {"pravucuH", "aSayizwa", "uzyata", "pranaRAma", "praranAma"}


def test_deer():
    """rajayati mfgAn (Kashika 6.4.24) is about deer only, so it must not be the first answer."""
    texts = [f.text.slp1 for f in conjugate_cell(verb("raYj.1+causative"), "lat", 3, 1)]
    assert texts[0] == "raYjayati" and "rajayati" in texts


def test_meaning_decides_the_voice():
    """uttizWati 'stands up', uttizWate 'strives' (1.3.24): both are given, and a note says when."""
    both = conjugate_cell(verb("ud-sTA.1"), "lat", 3, 1)
    assert {f.text.slp1 for f in both} == {"uttizWati", "uttizWate"}
    assert any(f.note and f.note.hi and f.note.en for f in both)


def test_other_voice_on_request_is_marked_rare():
    """The Dhatupatha has gam in parasmaipada only; epic texts are freer. Asked for, the form comes with a warning."""
    assert all(f.status == "rare" and f.note for f in conjugate_cell(verb("gam.1"), "lat", 3, 1, pada="A"))


def test_nasals_are_one_word():
    texts = [f.text.slp1 for f in conjugate_cell(verb("sam-gam.1"), "lat", 3, 1)]
    assert len({one_nasal(t) for t in texts}) < len(texts)


def test_do_not_with_mA():
    """note 04 §8: mA gamaH; the form has no a- in front."""
    assert without_augment(verb("gam.1"))[0].text.slp1 == "gamaH"


@pytest.mark.parametrize("prefixes, usual, other", [
    (["A"], "Agatya", "Agamya"), (["nis"], "nirgatya", "nirgamya"), (["prati", "A"], "pratyAgatya", "pratyAgamya"),
    (["sam", "A"], "samAgamya", "samAgatya"), (["ava"], "avagamya", "avagatya"), (["aBi"], "aBigamya", "aBigatya")])
def test_agatya_and_avagamya(prefixes, usual, other):
    """6.4.38 allows both. Which one people write differs by prefix: DCS has Agatya 385 times and Agamya 269 times."""
    from sanstok.contracts import VerbSpec
    from sanstok.forms import nonfinite
    made = nonfinite(VerbSpec(root="gam", gana=1, prefixes=prefixes, upadesha="ga\\mx~", padas=["P"]), "ya_absolutive")
    assert [(f.text.slp1, f.status) for f in made] == [(usual, "usual"), (other, "permitted")]


def test_ran_is_not_washed():
    from sanstok.contracts import VerbSpec
    from sanstok.forms import nonfinite
    run = VerbSpec(root="DAv", gana=1, prefixes=[], upadesha="DAvu~^", padas=["P"])
    assert [(f.text.slp1, f.status) for f in nonfinite(run, "ta")] == [("DAvita", "usual"), ("DOta", "permitted")]
    assert nonfinite(run, "tavat")[0].text.slp1 == "DAvitavat"


@pytest.mark.parametrize("name, first, second", [
    ("cal.1", "cAlayati", "calayati"), ("Bram.1", "BrAmayati", "Bramayati"),
    ("nam.1", "namayati", "nAmayati"), ("ud-nam.1", "unnamayati", "unnAmayati"), ("pari-nam.1", "pariRAmayati", "pariRamayati"),
    ("pra-jval.1", "prajvAlayati", "prajvalayati"), ("ud-Gaw.1", "udGAwayati", "udGawayati")])
def test_causatives_with_a_long_vowel_too(name, first, second):
    """Vidyut gives several of these only as 6.4.92 has them, short; the old texts prefer the long vowel (corpus counts in
    `corrections`), and Gita 18.61 has BrAmayan."""
    spec = verb(name).model_copy(update={"derived": "causative"})
    assert [f.text.slp1 for f in conjugate_cell(spec, "lat", 3, 1, "active", "P")] == [first, second]


def test_to_remind_is_long():
    """The root lists have smf twice; only "to long for" is short in the causative."""
    from sanstok.forms import analyse_verb_root
    for spec in analyse_verb_root("smf"):
        if spec.gana == 1:
            assert conjugate_cell(spec.model_copy(update={"derived": "causative"}), "lat", 3, 1, "active", "P")[0].text.slp1 == "smArayati"


def test_having_done_after_a_long_vowel():
    """6.4.56: -ay- stays only after a light syllable, so unnamayya but unnAmya."""
    for name, wanted in (("ud-nam.1", ["unnamayya", "unnAmya"]), ("pra-jval.1", ["prajvAlya", "prajvalayya"])):
        spec = verb(name).model_copy(update={"derived": "causative"})
        assert [f.text.slp1 for f in nonfinite(spec, "ya_absolutive")] == wanted


@pytest.mark.parametrize("derived, lat, lan", [("causative", "anvAgamayati", "anvAgamayat"), ("desiderative", "anvAjigamizati", "anvAjigamizat")])
def test_anu_keeps_its_n_before_a(derived, lat, lan):
    """Vidyut has avAgamayati and yAgamayati."""
    spec = verb("anu-A-gam.1").model_copy(update={"derived": derived})
    assert [conjugate_cell(spec, t, 3, 1, "active", "P")[0].text.slp1 for t in ("lat", "lan")] == [lat, lan]
    down = verb("ni-A-gam.1").model_copy(update={"derived": derived})
    assert conjugate_cell(down, "lat", 3, 1, "active", "P")[0].text.slp1 == "ny" + lat[3:]
    assert nonfinite(spec, "ta")[0].text.slp1.startswith("anvA")

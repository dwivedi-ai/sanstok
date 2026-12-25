"""Which word does a form belong to?"""

import pytest

from sanstok import dictionary


def answers(word: str) -> set[tuple]:
    out = set()
    for a in dictionary.lookup_form(word):
        f = a.features
        out.add((a.entry_id, f.gender, f.case, f.number) if f.case else (a.entry_id, f.lakara, f.person, f.number) if f.lakara else (a.entry_id, f.krt))
    return out


@pytest.mark.parametrize(("word", "expected"), [
    ("devezu", ("deva.n", "m", 7, 3)), ("devAH", ("deva.n", "m", 1, 3)), ("nadyAm", ("nadI.n", "f", 7, 1)), ("PalAni", ("Pala.n", "n", 1, 3)),
    ("rAjYaH", ("rAjan.n", "m", 6, 1)), ("gacCati", ("gam.v1", "lat", 3, 1)), ("AgacCati", ("A-gam.v1", "lat", 3, 1)), ("dadAti", ("dA.v3", "lat", 3, 1)),
    ("gatvA", ("gam.v1", "tva")), ("gantum", ("gam.v1", "tum")), ("Agatya", ("A-gam.v1", "ya_absolutive")), ("ca", ("ca.ind", None)),
])
def test_analysis(word, expected):
    assert expected in answers(word)


def test_final_anusvara_is_read_as_m():
    assert answers("jalaM") == answers("jalam")


def test_participle_belongs_to_its_verb():
    found = [a for a in dictionary.lookup_form("gataH") if a.entry_id == "gam.v1"]
    assert found and found[0].features.krt == "ta" and found[0].verb.root == "gam"


def test_causative_belongs_to_the_verb():
    found = [a for a in dictionary.lookup_form("kArayati") if a.verb and a.verb.root == "kf" and a.verb.gana == 8]
    assert found and found[0].features.derived == "causative"


def test_source_is_recorded_and_order_is_by_score():
    found = dictionary.lookup_form("devezu")
    assert {a.source for a in found} <= {"forms", "kosha"}
    own = [a.score for a in found if a.source == "forms"]
    assert own == sorted(own, reverse=True)


def test_nonsense_has_no_analysis():
    assert dictionary.lookup_form("qqqzzz") == []
    assert dictionary.lookup_form("") == []


def test_both_nasal_spellings_are_one_form():
    assert answers("saMkzepeRa") == answers("saNkzepeRa") != set()
    assert answers("saMgacCate") == answers("saNgacCate") != set()

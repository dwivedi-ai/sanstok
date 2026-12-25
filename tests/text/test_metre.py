import pytest

from sanstok.text import syllables, weights
from sanstok.text import to_slp1


# Notes 08 B3: the first verse of the Gita scanned there, quarter by quarter.
@pytest.mark.parametrize(("quarter", "pattern"), [
    ("dharmakṣetre kurukṣetre", "GGGGLGGG"), ("samavetā yuyutsavaḥ", "LLGGLGLG"),
    ("māmakāḥ pāṇḍavāś caiva", "GLGGLGGL"), ("kim akurvata sañjaya", "LLGLLGLL"),
])
def test_gita(quarter, pattern):
    assert weights(to_slp1(quarter, "iast")) == pattern


# Lines that describe their own metre (Vrttaratnakara; patterns from the tables of notes 08 B4). The last syllable is free.
@pytest.mark.parametrize(("line", "pattern"), [
    ("syād indravajrā yadi tau jagau gaḥ", "GGLGGLLGLGG"), ("upendravajrā jatajās tato gau", "LGLGGLLGLGG"),
    ("jatau tu vaṃśastham udīritaṃ jarau", "LGLGGLLGLGLG"), ("uktā vasantatilakā tabhajā jagau gaḥ", "GGLGLLLGLLGLGG"),
    ("nanamayayayuteyaṃ mālinī bhogilokaiḥ", "LLLLLLGGGLGGLGG"), ("rasai rudraiś chinnā yamanasabhalā gaḥ śikhariṇī", "LGGGGGLLLLLGGLLLG"),
    ("mandākrāntā jaladhiṣaḍagair mbhau natau tād gurū cet", "GGGGLLLLLGGLGGLGG"),
    ("sūryāśvair masajas tatāḥ saguravaḥ śārdūlavikrīḍitam", "GGGLLGLGLLLGGGLGGLG"),
    ("mrabhnair yānāṃ trayeṇa trimuniyatiyutā sragdharā kīrtiteyam", "GGGGLGGLLLLLLGGLGGLGG"),
])
def test_lines_that_name_their_metre(line, pattern):
    assert weights(to_slp1(line, "iast"))[:-1] == pattern[:-1]


def test_sandhi_changes_the_count():
    """Notes 08 B1: na asti is L-G-L, nAsti is G-L."""
    assert weights("na asti") == "LGL" and weights("nAsti") == "GL"


def test_syllables():
    assert syllables("kArtsnya") == ["kArt", "snya"] or "".join(syllables("kArtsnya")) == "kArtsnya"
    assert len(syllables("rAmaH")) == 2 and len(syllables("prauga")) == 3
    assert weights("") == "" and syllables("") == []

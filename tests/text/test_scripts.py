"""Letters and round trips. The letter tables are those of notes 01 section 1 (Unicode chart, Whitney, Scharf & Hyman)."""

import re
from pathlib import Path

import pytest
from vidyut.lipi import Scheme, transliterate

from sanstok.text import align, deva, iast, normalize, render, to_slp1

NOTES = Path(__file__).parents[2] / "docs/research_notes/How to write correct Sanskrit"

VOWELS = """a a अ|ā A आ|i i इ|ī I ई|u u उ|ū U ऊ|ṛ f ऋ|ṝ F ॠ|ḷ x ऌ|ḹ X ॡ|e e ए|ai E ऐ|o o ओ|au O औ"""
WITH_K = "a क|A का|i कि|I की|u कु|U कू|f कृ|F कॄ|x कॢ|X कॣ|e के|E कै|o को|O कौ"
CONSONANTS = """k k क|kh K ख|g g ग|gh G घ|ṅ N ङ|c c च|ch C छ|j j ज|jh J झ|ñ Y ञ|ṭ w ट|ṭh W ठ|ḍ q ड|ḍh Q ढ|ṇ R ण|t t त|th T थ|d d द|dh D ध|n n न
|p p प|ph P फ|b b ब|bh B भ|m m म|y y य|r r र|l l ल|v v व|ś S श|ṣ z ष|s s स|h h ह"""


def rows(table):
    return [r.split() for r in table.replace("\n", "").split("|")]


@pytest.mark.parametrize(("latin", "slp1", "letter"), rows(VOWELS))
def test_vowels(latin, slp1, letter):
    assert (deva(slp1), iast(slp1)) == (letter, latin)
    assert to_slp1(letter) == to_slp1(latin, "iast") == slp1


@pytest.mark.parametrize(("slp1", "syllable"), rows(WITH_K))
def test_vowel_signs(slp1, syllable):
    assert deva("k" + slp1) == syllable
    assert to_slp1(syllable) == "k" + slp1


@pytest.mark.parametrize(("latin", "slp1", "letter"), rows(CONSONANTS))
def test_consonants(latin, slp1, letter):
    assert deva(slp1 + "a") == letter and deva(slp1) == letter + "्"
    assert iast(slp1 + "a") == latin + "a"
    assert to_slp1(letter) == to_slp1(latin + "a", "iast") == slp1 + "a"


# Words printed in notes 01, sections 1 to 5, in all three writings.
@pytest.mark.parametrize(("devanagari", "latin", "slp1"), [
    ("प्रउग", "prauga", "prauga"), ("अर्क", "arka", "arka"), ("दीर्घ", "dīrgha", "dIrGa"), ("निरृति", "nirṛti", "nirfti"),
    ("कार्त्स्न्य", "kārtsnya", "kArtsnya"), ("लिड्भिः", "liḍbhiḥ", "liqBiH"), ("क्षत्र", "kṣatra", "kzatra"), ("ज्ञान", "jñāna", "jYAna"),
    ("नास्ति", "nāsti", "nAsti"), ("सोऽहम्", "so'ham", "so'ham"),
])
def test_words(devanagari, latin, slp1):
    assert deva(slp1) == devanagari
    assert to_slp1(devanagari) == slp1
    if latin != "prauga":                                    # IAST cannot show hiatus; that is why `iast` writes aü
        assert iast(slp1) == latin and to_slp1(latin, "iast") == slp1


def test_hiatus_survives():
    assert to_slp1(iast("prauga"), "iast") == "prauga" and to_slp1(iast("titau"), "iast") == "titau"


@pytest.mark.parametrize("joiner", ["\u200c", "\u200d"])
def test_joiners_have_no_sound(joiner):
    """Notes 01 section 2, table of ZWNJ and ZWJ."""
    assert to_slp1("क्" + joiner + "ष") == "kza"


def words_of_the_notes():
    found = set()
    for file in NOTES.glob("0[2-9]*.md"):
        found |= set(re.findall(r"\*([a-zāīūṛṝḷṃḥṅñṭḍṇśṣ]+)\*", file.read_text(encoding="utf-8")))
    return sorted(w for w in found if re.search("[āīūṛṝḷṃḥṅñṭḍṇśṣ]", w))      # without a mark it may be an English word


def test_every_word_of_the_notes_goes_round():
    """Also against vidyut.lipi, an independent converter."""
    words = words_of_the_notes()
    assert len(words) > 1100
    for word in words:
        slp1 = to_slp1(word, "iast")
        assert slp1 == transliterate(word, Scheme.Iast, Scheme.Slp1), word
        if not re.search("[aAiIuUfFxeEoO]{2}", slp1):         # vidyut.lipi loses a vowel in hiatus
            assert deva(slp1) == transliterate(slp1, Scheme.Slp1, Scheme.Devanagari), word
        assert iast(slp1).replace("ï", "i").replace("ü", "u") == word
        for scheme in ("devanagari", "iast", "hk", "itrans", "velthuis", "wx", "slp1"):
            assert to_slp1(render(slp1, scheme), scheme) == slp1, (word, scheme)


# One line of the Gita (1.1) in every scheme, as the usual scheme tables spell it (Wikipedia comparison, notes 01 section 7).
GITA = "DarmakzetrekurukzetresamavetAyuyutsavaH"


@pytest.mark.parametrize(("scheme", "text"), [
    ("devanagari", "धर्मक्षेत्रेकुरुक्षेत्रेसमवेतायुयुत्सवः"), ("iast", "dharmakṣetrekurukṣetresamavetāyuyutsavaḥ"),
    ("hk", "dharmakSetrekurukSetresamavetAyuyutsavaH"), ("itrans", "dharmakShetrekurukShetresamavetAyuyutsavaH"),
    ("velthuis", "dharmak.setrekuruk.setresamavetaayuyutsava.h"), ("wx", "XarmakRewrekurukRewresamavewAyuyuwsavaH"), ("slp1", GITA),
])
def test_schemes(scheme, text):
    assert to_slp1(text, scheme) == GITA
    assert render(GITA, scheme) == text


def test_nasal_l():
    """Notes 02 C6: vidvAn + liKati; the dot stands on the vowel before in Devanagari."""
    assert deva("vidvAl~liKati") == "विद्वाँल्लिखति"
    assert to_slp1("विद्वाँल्लिखति") == "vidvAl~liKati"


def test_punctuation_and_digits():
    assert deva("rAmaH . 25 ..") == "रामः । २५ ॥"
    assert to_slp1("रामः । २५ ॥") == "rAmaH . 25 .."


def test_normalize():
    """8.3.23 and 8.4.58-59: the same word with M or a class nasal."""
    assert normalize("saMgacCati") == normalize("saNgacCati") == "saNgacCati"
    assert normalize("rAmaM") == "rAmam" and normalize("saMskfta") == "saMskfta" and normalize("aMSa") == "aMSa"


def test_align_points_back():
    text = "rāmaḥ gacchati"
    a = align(text)
    at = a.slp1.index("gacCati")
    start, end = a.source(at, at + len("gacCati"))
    assert text[start:end] == "gacchati"

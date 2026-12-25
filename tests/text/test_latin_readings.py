import re
import time
import unicodedata

import pytest

from sanstok.text import detect, normalize, readings, to_slp1

# The same few words in each scheme; the spellings follow the scheme tables of notes 01 section 7.
@pytest.mark.parametrize(("text", "scheme"), [
    ("रामः", "devanagari"), ("१२", "devanagari"), ("rāmaḥ", "iast"), ("RĀMAḤ", "iast"), ("rāma vanaṁ", "iast"),
    ("rAmaH vanaM gacchati", "hk"), ("kRSNa", "hk"), ("saMskRtam", "hk"), ("dharmakSetre kurukSetre samavetA yuyutsavaH", "hk"), ("jJAnam", "hk"),
    ("raamaH", "itrans"), ("kRRiShNa", "itrans"), ("j~nAnam", "itrans"), ("dharmakShetre kurukShetre samavetA yuyutsavaH", "itrans"),
    ("rAmaH", "slp1"), ("kfzRa", "slp1"), ("saMskftam", "slp1"), ("jYAnam", "slp1"), ("rAmo gacCati", "slp1"), ("BagavadgItA", "slp1"),
    ("k.r.s.na", "velthuis"), ("sa.msk.rtam", "velthuis"), ("dharmak.setre kuruk.setre samavetaa yuyutsava.h", "velthuis"),
    ("kqRNa", "wx"), ("saMskqwam", "wx"), ("XarmakRewre kurukRewre samavewA yuyuwsavaH", "wx"),
])
def test_scheme_is_recognised(text, scheme):
    assert detect(text) == scheme


@pytest.mark.parametrize("text", ["dharma", "vana", "gacchati", "Rama", "Krishna", "Namaste", "NAMASTE", "swami", "laxmi", "hello world", "How are you", "aham", "tat", ""])
def test_unmarked_text_is_plain(text):
    assert detect(text) == "plain"


# What a Hindi speaker types, and the word meant.
@pytest.mark.parametrize(("typed", "meant"), [
    ("namaste", "namaste"), ("sanskrit", "saMskfta"), ("krishna", "kfzRa"), ("yog", "yoga"), ("dharm", "Darma"), ("shakti", "Sakti"),
    ("gita", "gItA"), ("lakshmi", "lakzmI"), ("vishnu", "vizRu"), ("gyan", "jYAna"), ("jnana", "jYAna"), ("yajna", "yajYa"), ("rishi", "fzi"),
    ("vidya", "vidyA"), ("shanti", "SAnti"), ("pustak", "pustaka"), ("gachchhati", "gacCati"), ("panchatantra", "paYcatantra"),
    ("mahabharata", "mahABArata"), ("Rama", "rAma"), ("aham", "aham"),
])
def test_readings_of_everyday_words(typed, meant):
    assert meant in readings(typed)


def test_readings_are_bounded_and_ordered():
    assert readings("namaste")[0] == "namaste"
    assert all(len(readings(w, 5)) <= 5 for w in ("sanskrit", "mahabharatam", "Krishna"))
    assert readings("") == [] and readings("123") == []
    got = readings("samskritam")
    assert len(got) == len({normalize(x) for x in got}) <= 40


def natural(word):
    """How such a word is usually typed: no marks, sh for both sibilants, ri for the vowel, ch for c."""
    word = word.replace("ch", "CH").replace("c", "ch").replace("CH", "chh").replace("jñ", "jn").replace("ṛ", "ri").replace("ś", "sh").replace("ṣ", "sh")
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def test_readings_find_the_words_of_the_notes():
    from test_scripts import words_of_the_notes
    words = [w for w in words_of_the_notes() if len(w) > 2 and re.search("[āīūṛṃḥṅñṭḍṇśṣ]", w)]
    found = sum(normalize(to_slp1(w, "iast")) in readings(natural(w)) for w in words)
    assert found / len(words) > 0.95


def test_readings_are_quick():
    start = time.perf_counter()
    readings("mahabharatakathanam")
    assert time.perf_counter() - start < 0.1

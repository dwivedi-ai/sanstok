"""The tokenizer never loses or moves a character. Needs no built data."""

import random
import time

import pytest

from sanstok.reader import tokenize

LETTERS = "कखगािीुूृेैोौंःँ्ऽ।॥०१ abcāīṃḥśṣ~^.'\"|:;-\u200c\u200d\ufeff😀👍🏽\n\tSI\u00a0é़क़ऑ"


def whole(text):
    pieces = tokenize(text)
    assert "".join(p.text for p in pieces) == text
    assert all(p.text and text[p.start : p.end] == p.text for p in pieces)
    return pieces


@pytest.mark.parametrize("text", [
    "", "  \n\n", "रामः वनं गच्छति।", "राम: वनं गच्छति|", "rāmaḥ vanaṃ gacchati.", "ramah vanam gacchati",
    "मम computer अस्ति 😀👍🏽! १२.५ रूप्यकाणि", "सो\u200dऽहम् ।। १ ।।", "ा्ंः", "👨‍👩‍👧‍👦 é e\u0301 ﷺ", "तेऽपि कोʼपि को'पि",
])
def test_nothing_is_lost(text):
    whole(text)


def test_nothing_is_lost_in_random_text():
    rng = random.Random(7)
    for _ in range(5_000):
        whole("".join(rng.choice(LETTERS) for _ in range(rng.randrange(15))))


def test_kinds():
    kinds = [(p.text, p.kind) for p in tokenize("मम computer अस्ति, 😀 १२।") if p.kind != "space"]
    assert kinds == [("मम", "word"), ("computer", "word"), ("अस्ति", "word"), (",", "punct"), ("😀", "other"), ("१२", "digit"), ("।", "punct")]


def test_a_typed_colon_after_a_word_is_a_visarga():
    assert [p.text for p in tokenize("राम: वनं गच्छति")][0] == "राम:"


def test_long_text_is_quick():
    began = time.perf_counter()
    whole("रामः वनं गच्छति। " * 20_000)
    assert time.perf_counter() - began < 15                  # about 2 s; the rest is for a busy machine

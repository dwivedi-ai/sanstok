"""What a finding looks like: place, words for a beginner in both languages, real rules, corrections that hold.

Not covered: whether the explanation is a good one. That was read by hand for each code once.
"""

from __future__ import annotations

import random
import time

import pytest
from material import faults, pairs

from sanstok import library
from sanstok.checker import check, parts

WRONG = [w for _, w, _ in pairs()] + [w for _, w, _ in faults()][::3]


@pytest.mark.parametrize("text", WRONG)
def test_a_finding_is_complete_and_its_corrections_hold(text):
    result = check(text)
    errors = {d.code for d in result.diagnostics if d.level == "error"}
    assert result.ok == (not errors)
    for d in result.diagnostics:
        assert 0 <= d.start < d.end <= len(text)
        assert all(library.rule(r.id) for r in d.rules)
        for words in (d.title, d.explain, *d.hints):
            assert words.hi and words.en
            assert "{" not in words.hi + words.en
        if d.level != "suggestion":
            assert d.rules and 1 <= len(d.hints) <= 3
        for fix in d.fixes:
            changed = text
            for e in sorted(fix.edits, key=lambda e: -e.start):
                changed = changed[:e.start] + e.text + changed[e.end:]
            assert fix.result in changed
            after = check(fix.result)
            assert {x.code for x in after.diagnostics if x.level == "error"} <= errors
            assert after.understood >= min(result.understood, 0.99) or len(after.diagnostics) <= len(result.diagnostics)


@pytest.mark.parametrize("text", ["बालकः गच्छन्ति", "अहं पुस्तकानि पठितम्", "बालिका गतः", "गुरुं नमः", "तौ वदति"])
def test_one_mistake_is_told_once(text):
    assert len([d for d in check(text).diagnostics if d.level != "suggestion"]) == 1


def test_places_in_a_text_of_several_paragraphs():
    text = "रामः वनं गच्छति ।\n\nसीता हसति । बालकः गच्छन्ति ।\n\nसः पठति ।"
    [found] = check(text).diagnostics
    assert text[found.start:found.end] == "गच्छन्ति"
    assert [text[a:b] for a, b in found.related] == ["बालकः"]
    assert len(list(parts(text))) == 3


def test_other_scripts():
    latin = "bālakaḥ gacchanti"
    [found] = check(latin).diagnostics
    assert (latin[found.start:found.end], found.fixes[0].result) == ("gacchanti", "bālakaḥ gacchati")


def test_words_apart_are_accepted():
    assert check("रामः अत्र आगच्छति । सः अपि इच्छति एव ।").ok
    assert not [d for d in check("रामः अत्र आगच्छति ।").diagnostics if d.level != "suggestion"]


def test_an_unknown_word_is_not_an_error():
    result = check("सः झणकिटं पश्यति")
    assert {d.level for d in result.diagnostics} == {"unknown"}
    assert result.ok and result.understood < 1


def test_score():
    clean, faulty = check("बालकः पुस्तकं पठति । सः गृहं गच्छति ।").score, check("बालकः पुस्तकं पठन्ति । सः गृहं गच्छति ।").score
    assert clean.accuracy > faulty.accuracy
    assert (clean.words, clean.clauses) == (6, 2)


def test_nothing_makes_it_fail():
    rng = random.Random(3)
    letters = "कखगचजटतनपमयरलवशसहािीुूेैोौ्ंः ।अआइउएओ'ऽx1"
    for start in ("रामः वनं गच्छति ।", "ॐ", "hello world", "मैं घर जाता हूँ", "", " ", "।।", "चेत्", "🙂 रामः"):
        for _ in range(6):
            text = list(start)
            for _ in range(3):
                text.insert(rng.randrange(len(text) + 1), rng.choice(letters))
            result = check("".join(text))
            assert all(0 <= d.start <= d.end <= len(text) for d in result.diagnostics)


def test_speed_once_warm():
    """Under 300 ms for a normal sentence, on sentences it has not seen; a paragraph seen before is there at once."""
    check("रामः वनं गच्छति")
    nouns = ["बालकः", "नृपः", "मुनिः", "कविः", "वृद्धः"]
    texts = [f"{n} {place} सुन्दरं पुष्पं दृष्ट्वा गृहम् आगच्छत् ।" for n in nouns for place in ("प्रातः वने", "नद्याः तीरे")]
    times = []
    for t in texts:
        begin = time.perf_counter()
        check(t)
        times.append(time.perf_counter() - begin)
    assert sorted(times)[len(times) // 2] < 0.3
    begin = time.perf_counter()
    check(texts[0])
    assert time.perf_counter() - begin < 0.02

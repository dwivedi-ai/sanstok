"""Typing errors of notes 01 section 2 (encoding errors) and section 5 (punctuation)."""

import pytest

from sanstok.text import clean, origins, to_slp1


def applied(text, edits):
    out, last = "", 0
    for start, end, new in edits:
        assert start >= last
        out, last = out + text[last:start] + new, end
    return out + text[last:]


CASES = [
    ("राम: गच्छति |", "रामः गच्छति ।"), ("दु:खम्", "दुःखम्"), ("राम: गच्छति || १ ||", "रामः गच्छति ॥ १ ॥"), ("सोSपि", "सोऽपि"), ("सो'पि ।।", "सोऽपि ॥"),
    ("अाचार्यः", "आचार्यः"), ("क्‌षेत्रम्", "क्षेत्रम्"), ("क्रीड़ा", "क्रीडा"), ("कंा", "कां"), ("rāma: gacchati", "rāmaḥ gacchati"),
    ("rāma\u0323", None), ("gaccha\u200bti", "gacchati"), ("राम\u00a0गच्छति", "राम गच्छति"),
]


@pytest.mark.parametrize(("typed", "meant"), CASES)
def test_repairs(typed, meant):
    cleaned, edits = clean(typed)
    if meant:
        assert cleaned == meant
    assert applied(typed, edits) == cleaned


@pytest.mark.parametrize("text", ["१०:३०", "10:30", "रामः वनं गच्छति । सः तत्र अस्ति ॥", "rāmaḥ vanaṃ gacchati.", "http://example.org", ""])
def test_good_text_is_left_alone(text):
    assert clean(text) == (text, [])


def test_positions_map_back():
    typed = "राम: गच्छति |"
    cleaned, edits = clean(typed)
    back = origins(typed, edits)
    assert len(back) == len(cleaned)
    at = cleaned.index("ः")
    assert typed[slice(*back[at])] == ":"
    assert typed[slice(*back[-1])] == "|"
    assert to_slp1(cleaned) == "rAmaH gacCati ."

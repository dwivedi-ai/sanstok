"""Mistakes that must be seen: Dwivedi's and Charudeva's pairs, the `fix` exercises of the lessons, wrong examples on rule cards.

pairs.txt says of each whether it is an error, a disputed usage or a matter of taste. MISSED lists what is known to slip
through; it may only shrink. Not covered: wrong word sense, wrong but possible case, and style, which need the meaning.
"""

from __future__ import annotations

from collections import Counter

import pytest
from material import card_examples, faults, pairs, plain

from sanstok.checker import check

MISSED = {
    "मम गृहे आगते सः अहसत्",                                   # may mean "when my house had come"
    "सः बुद्धिना कार्यं करोति",                                   # budDi in the masculine stands at the end of compounds
    "पञ्च पुस्तकानि च पुष्पाणि सन्ति",                              # ca can link to the sentence before
    "अनुजानीहि मां गन्तुम्",
    "तम् अहम् अमिलम्",
}
SEEN = {"error", "check", "unknown"}


def seen(text: str) -> bool:
    return any(d.level in SEEN for d in check(text).diagnostics)


@pytest.mark.parametrize("wrong, right", [(w, r) for kind, w, r in pairs() if kind == "error" and w not in MISSED])
def test_teachers_errors_are_seen(wrong, right):
    assert seen(wrong)


def test_most_of_them_get_the_printed_correction():
    known = [(w, r) for kind, w, r in pairs() if kind == "error"]
    found = [w for w, r in known if any(plain(f.result) == plain(r) for d in check(w).diagnostics for f in d.fixes)]
    assert len(found) >= 0.6 * len(known)


def test_disputed_usage_is_shown_but_never_an_error():
    for kind, text, _ in pairs():
        if kind == "disputed":
            assert "error" not in {d.level for d in check(text).diagnostics}, text


def test_fix_exercises_by_stage():
    """The first three stages teach grammar, the last two mostly style and meaning, which no rule decides."""
    all_, caught = Counter(), Counter()
    for where, wrong, _ in faults():
        all_[where[0]] += 1
        caught[where[0]] += seen(wrong)
    for stage in "ABC":
        assert caught[stage] >= 0.85 * all_[stage], (stage, caught[stage], all_[stage])


def test_wrong_examples_of_rule_cards():
    wrong = card_examples()[1]
    assert sum(map(seen, wrong)) >= 0.7 * len(wrong)


@pytest.mark.parametrize("text, code", [
    ("बालकः गच्छन्ति", "agree.number"), ("बालकाः पुस्तकं पठति", "agree.number"), ("तौ वदति", "agree.number"),
    ("सः अपि ग्रामे वसन्ति", "agree.number"), ("शतं छात्राः अस्ति", "agree.number"), ("खगाः वृक्षे उपविशति", "agree.number"),
    ("अहं गच्छति", "agree.person"), ("भवान् गच्छसि", "agree.bhavat"), ("बालिका गतः", "agree.participle"),
    ("बालिका हसन् अवदत्", "agree.participle"), ("तस्य तेजः महान् अस्ति", "agree.adj-noun"), ("त्रयः बालिकाः", "agree.numeral"),
    ("जलस्य विना कः जीवति", "case.word-frame"), ("सैनिकाः ग्रामस्य रक्षन्ति", "case.object"),
    ("सः बालिका पठति", "agree.pronoun"), ("एकः मुनि प्रतिवसति", "form.bare-noun"), ("एतत् पुस्तक मम अस्ति", "form.bare-noun"),
    ("मम सखायः आगतानि", "agree.participle"), ("एतत् जलम् अस्ते", "form.pada"), ("नृपतिना धणम् दत्तम्", "form.unknown"), ("अहं पुस्तकानि पठितम्", "voice.ta-agent"), ("आगत्वा सः वदति", "form.prefix-tva"),
    ("वृक्षम् पश्यामि अस्मि", "hindi.extra-is"),
])
def test_beginners_mistakes(text, code):
    """Rules 1.4.22, 1.4.105, 1.4.108, 2.3.18, 7.1.37 and the notes they are taken from (07 sections 1 and 2)."""
    assert code in {d.code for d in check(text).diagnostics}

"""Short, plain sentences on everyday themes: the right ones draw no remark, a slip is seen and its repair offered.

The sentences are in simple.txt. They were made for the checker, so the share of slips found here says nothing about slips that
nobody has thought of. Not covered: sentences of more than nine words, verse, and slips that make another right sentence.
"""

import re

import pytest
from material import HERE

from sanstok.checker import check
from sanstok.text import to_slp1

LINES = [line for line in (HERE / "simple.txt").read_text().splitlines() if line and not line.startswith("#")]
RIGHT = [line[2:] for line in LINES if line.startswith("+ ")]
SLIPS = [tuple(part.strip() for part in line.split("|")) for line in LINES if "|" in line and not line.startswith("? ")]


def remarks(text: str):
    """All but matters of taste; a slip that makes a word of no language is reported as unknown."""
    return [d for d in check(text).diagnostics if d.level != "suggestion"]


def words(text: str) -> set[str]:
    """Final m however it is written; pattra and patra are one word."""
    return {re.sub("[mM]$", "m", to_slp1(word)).replace("tt", "t") for word in re.split(r"[\s।?]+", text) if word}


@pytest.mark.parametrize("text", RIGHT)
def test_a_right_sentence_draws_no_remark(text):
    assert remarks(text) == []


@pytest.mark.parametrize("wrong, meant", SLIPS)
def test_a_slip_is_seen_and_the_right_form_offered(wrong, meant):
    found = remarks(wrong)
    assert found
    assert words(meant) <= {word for d in found for fix in d.fixes for word in words(fix.result)}


@pytest.mark.parametrize("wrong, meant", SLIPS)
def test_a_repair_brings_no_new_error(wrong, meant):
    found = remarks(wrong)
    errors = sum(d.level == "error" for d in found)
    for fix in (fix for d in found for fix in d.fixes):
        assert sum(d.level == "error" for d in remarks(fix.result)) <= errors


@pytest.mark.parametrize("text", ["तौ फलं खादन्ति", "ते बालकः क्रीडति", "मम मित्राः आगच्छन्ति", "मह्यम् एतत् न जानामि", "सेवकः भारः वहति", "अहं कारनं न जानामि"])
def test_what_has_a_second_reading_is_only_asked_about(text):
    assert {d.level for d in remarks(text)} == {"check"}


@pytest.mark.parametrize("text", ["रामेन पाठः पठितः", "सः बालकेण सह गच्छति", "वयं ग्रामे वसन्ति", "मम पुत्री गतवान्", "मम माता गतः"])
def test_what_has_no_right_reading_is_an_error(text):
    assert "error" in {d.level for d in remarks(text)}

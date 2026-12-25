"""One-click changes, against results printed in the notes or worked out by hand from their rules (change_cases.txt).

The readings are made by hand (handmade.py), so these tests do not depend on the reader; `test_real_reader.py` does the
same with the real one. Not covered: sentences with two finite verbs, relative clauses and quotations, which get no
changes at all, and whether a change is worth offering.
"""

from __future__ import annotations

import time
from pathlib import Path

import handmade
import pytest
from request import rows

from sanstok import dictionary, sandhi
from sanstok.composer import CannotBuild, apply_change, changes
from sanstok.composer.subject import feminine_of, masculine_of

CASES = rows(Path(__file__).with_name("change_cases.txt"))


@pytest.fixture(autouse=True)
def made_by_hand(monkeypatch):
    handmade.use(monkeypatch)


def joined(line: str, style: str = "lasting") -> str:
    words = line.split()
    return sandhi.link([w.rstrip("^") for w in words], [{"dual"} if w.endswith("^") else None for w in words], style).text


def result(sentence: str, change: str, style: str = "lasting") -> str:
    found = {c.id: c for c in changes(handmade.write(sentence, style))}
    return found[change].result.slp1 if change in found else "-"


def test_enough_cases():
    assert len(CASES) >= 150


@pytest.mark.parametrize(("source", "sentence", "change", "wanted"), CASES, ids=[f"{n}:{c[2]}:{c[1]}" for n, c in enumerate(CASES)])
def test_change(source, sentence, change, wanted):
    assert result(sentence, change) == (joined(wanted) if wanted != "-" else "-")


@pytest.mark.parametrize("style", ["simple", "lasting", "traditional"])
@pytest.mark.parametrize("case", [c for c in CASES if c[3] != "-"][::6], ids=lambda c: f"{c[2]}:{c[1]}")
def test_keeps_the_way_of_joining(case, style):
    """Told from the text alone, so only where the text shows it."""
    _, sentence, change, wanted = case
    if len({joined(sentence, s) for s in ("simple", "lasting", "traditional")}) == 3:
        assert result(sentence, change, style) == joined(wanted, style)


def test_says_what_changed_and_why():
    change = apply_change(handmade.write("sundaraH bAlakaH maDuram Palam KAdati ."), "passive")
    assert [(old.slp1, new.slp1) for old, new, _ in change.changed] == [
        ("sundaraH", "sundareRa"), ("bAlakaH", "bAlakena"), ("KAdati", "KAdyate")]
    assert all(why.hi and why.en for _, _, why in change.changed)


def test_added_and_removed_words():
    added = apply_change(handmade.write("bAlakaH gacCati"), "negative").changed
    assert [(old.slp1, new.slp1) for old, new, _ in added] == [("", "na")]
    gone = apply_change(handmade.write("saH vane vasati sma"), "present").changed
    assert [(old.slp1, new.slp1) for old, new, _ in gone] == [("sma", "")]


@pytest.mark.parametrize("sentence", [
    "yadA saH gacCati tadA aham paWAmi", "saH gacCati aham paWAmi", "bAlakaH", "bAlakaH pustakam", "saH bAlakaH iti vadati",
])
def test_beyond_us_gets_nothing(sentence):
    assert changes(handmade.write(sentence)) == []


def test_two_readings_two_results_no_offer():
    """mitram paSyati: a friend sees, or someone sees a friend. Who sees decides the passive."""
    found = {c.id for c in changes(handmade.write("mitram paSyati"))}
    assert "past" in found and not found & {"passive", "many", "i"}


@pytest.mark.parametrize(("man", "woman"), [("bAlaka.n", "bAlikA.n"), ("putra.n", "putrI.n"), ("rAjan.n", "rAjYI.n"), ("pati.n", "patnI.n")])
def test_partners(man, woman):
    """Each pair is in the dictionary as two words with these meanings."""
    assert feminine_of(dictionary.get(man)).id == woman and masculine_of(dictionary.get(woman)).id == man


@pytest.mark.parametrize("word", ["guru.n", "mitra.n", "pitf.n", "vfkza.n", "siMha.n"])
def test_no_partner_is_guessed(word):
    assert feminine_of(dictionary.get(word)) is None


def test_unknown_change():
    with pytest.raises(CannotBuild):
        apply_change(handmade.write("bAlakaH gacCati"), "no-such-change")


def test_speed():
    lines = [handmade.write(c[1]) for c in CASES]
    for line in lines:
        changes(line)
    slowest = 0.0
    for line in lines:
        start = time.perf_counter()
        changes(line)
        slowest = max(slowest, time.perf_counter() - start)
    assert slowest < 0.1

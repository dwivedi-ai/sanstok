"""Meaning to sentence, against sentences printed in the notes or worked out by hand from their rules (build_cases.txt).

Not covered: whether a sentence is good style; verbs whose frames the library only guesses; tenses other than the five a
learner writes, beyond a few checks; and these clauses of the engine review, which need a second verb or a comparison and so do not fit in one
request: saH jalam pAtum icCati; bAlikA gacCantI pustakam paWati; rAme gate sItA roditi; gozu duhyamAnAsu saH gacCati; aham
rugRaH asmi iti saH avadat; yadi saH Agamizyat tarhi aham agamizyam; rAmaH SyAmAt pawutaraH asti; rAmaH gacCati sItA paWati ca.
Also not made: mA gacCa (we write mA gamaH), and a sentence without its asti. saH vanam gatvA siMham apaSyat is among the changes.
"""

from __future__ import annotations

import re
import time
from pathlib import Path

import pytest
from request import request, rows

from sanstok import library
from sanstok.composer import CannotBuild, build

CASES = rows(Path(__file__).with_name("build_cases.txt"))


def words(text: str, style: str = "lasting") -> list[str]:
    return [form.text.slp1 for form in build(request(text), style).words]


def test_enough_cases():
    assert len(CASES) >= 200


@pytest.mark.parametrize(("source", "asked", "wanted"), CASES, ids=[f"{n}:{c[2]}" for n, c in enumerate(CASES)])
def test_sentence(source, asked, wanted):
    if wanted.startswith("~"):
        assert sorted(words(asked)) == sorted(wanted[1:].split())
    else:
        assert words(asked) == wanted.split()


@pytest.mark.parametrize(("asked", "style", "wanted"), [
    ("gam.v1 agent=rAma.name place=vana.n", "simple", "rAmaH vanaM gacCati"),
    ("gam.v1 agent=rAma.name place=vana.n", "lasting", "rAmo vanaM gacCati"),
    ("as.v2 not agent=tad.pron predicate=cora.n", "simple", "saH coraH nAsti"),
    ("as.v2 agent=tad.pron", "lasting", "so'sti"),
    ("dfS.v1 agent=asmad.pron object=nadI.n lan", "traditional", "ahaM nadImapaSyam"),
    ("gam.v1 agent=bAlaka.n*2 +atra.ind", "traditional", "atra bAlakO gacCataH"),
    ("pac.v1 agent=yuzmad.pron agent=devadatta.name", "lasting", "tvaM devadattaSca pacaTaH"),
])
def test_joining_follows_the_style(asked, style, wanted):
    """Notes 02 §8 and 09 §1."""
    assert build(request(asked), style).text.slp1.replace(" ", "") == wanted.replace(" ", "")


@pytest.mark.parametrize(("asked", "why"), [
    ("svap.v2 agent=bAlaka.n object=Pala.n", "a verb without an object"),
    ("gam.v1 agent=bAlaka.n passive", "a passive without anything acted on"),
    ("paW.v1 impersonal agent=bAlaka.n object=pustaka.n", "an impersonal with an object"),
    ("pac.v1:causative passive agent=rAma.name causee=Bftya.n object=odana.n", "two words in the by-case"),
    ("gam.v1 krt:at agent=bAlaka.n", "a present participle is no predicate (notes 05 §1)"),
    ("gam.v1 krt:tavat passive agent=bAlaka.n", "-tavat is active only"),
    ("vas.v1 lan agent=tad.pron +sma.ind", "sma goes with the present"),
    ("gam.v1 lit agent=asmad.pron", "the past of what was not seen, with I"),
    ("kf.v8 passive lot not object=kArya.n", "a ban in the passive"),
    ("dA.v3 agent=bAlaka.n object=Pala.n@3", "a case the verb does not take"),
    ("gam.v1 agent=bAlaka.n predicate=paRqita.n", "a predicate without a verb of being"),
    ("gam.v1 agent=nosuchword.n", "a word that does not exist"),
    ("gam.v1 agent=bAlaka.n +iti.ind", "iti needs two clauses"),
    ("sundara.adj agent=bAlaka.n", "not a verb"),
])
def test_refuses(asked, why):
    with pytest.raises(CannotBuild) as no:
        build(request(asked))
    assert no.value.message.hi and no.value.message.en


@pytest.mark.parametrize("case", CASES[::5], ids=[c[2] for c in CASES[::5]])
def test_every_word_is_explained(case):
    built = build(request(case[1]))
    assert len(built.words) == len(built.why)
    for form, line in zip(built.words, built.why, strict=True):
        assert re.search("[\u0900-\u097f]", line.hi) and not re.search("[\u0900-\u097f]", line.en)
        assert line.hi[-1] in "।?" and line.en[-1] in ".?"
        assert not re.search("है है|हैं है", line.hi)
        if form.features.case or form.features.lakara:
            assert form.text.iast in line.en and form.text.deva in line.hi
        assert all(library.rule(r.id) for r in form.rules[:1])


def test_the_example_of_the_task():
    """लड़के को is the receiver, so बालकाय."""
    built = build(request("dA.v3 agent=asmad.pron recipient=bAlaka.n object=Pala.n"))
    line = built.why[[w.text.slp1 for w in built.words].index("bAlakAya")]
    assert "चतुर्थी" in line.hi and "लड़का" in line.hi and "dative" in line.en


def test_causative_is_named():
    built = build(request("pac.v1:causative agent=rAma.name causee=Bftya.n object=odana.n"))
    assert "having someone do it" in built.why[-1].en and "करवाना" in built.why[-1].hi


def test_disputed_gender_is_said():
    """A masculine and a feminine thing: Apte and Kale differ from Speijer (notes 07 §1)."""
    built = build(request("dfS.v1 krt:ta agent=asmad.pron object=vfkza.n object=nadI.n"))
    assert [w.text.slp1 for w in built.words][-1] == "dfzwO" and "Speijer" in built.why[-1].en


def test_speed():
    asked = [request(c[1]) for c in CASES]
    for spec in asked:
        build(spec)
    slowest = 0.0
    for spec in asked:
        start = time.perf_counter()
        build(spec)
        slowest = max(slowest, time.perf_counter() - start)
    assert slowest < 0.1

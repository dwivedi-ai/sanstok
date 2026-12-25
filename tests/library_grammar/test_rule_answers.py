"""What the library answers, against cases stated in the grammars. The source stands beside each line.

Only frames are checked here. The wording of the cards has been read by no Sanskrit teacher yet.
"""

from __future__ import annotations

import subprocess
import sys
import time

import pytest

from sanstok.library import accepted_cases, false_friend, frame_sets, frames, rule, rule_ids, rules

# verb or word, role, cases that must be accepted, cases that must not be
STATED = [
    ("ruc.v1", "recipient", {4}, {2, 6}),             # Kashika 1.4.33 devadattAya rocate modakaH
    ("svad.v1", "recipient", {4}, {2}),               # Kashika 1.4.33
    ("spfh.v10", "recipient", {4}, {7}),              # Kashika 1.4.36 puzpeByaH spfhayati
    ("Df.v10", "recipient", {4}, {2}),                # Kashika 1.4.35 devadattAya SataM DArayati
    ("dA.v3", "recipient", {4}, {2, 3}),              # Kashika 1.4.32 upADyAyAya gAM dadAti
    ("kruD.v4", "recipient", {4}, {2, 3}),            # Kashika 1.4.37 devadattAya kruDyati
    ("aBi-kruD.v4", "object", {2}, {4}),              # Kashika 1.4.38 devadattam aBikruDyati
    ("prati-Sru.v1", "recipient", {4}, {2}),          # Kashika 1.4.40
    ("praC.v6", "object", {2}, {3, 4}),               # Kashika 1.4.51 mARavakaM panTAnaM pfcCati
    ("praC.v6", "content", {2}, {3}),
    ("yAc.v1", "object", {2}, {4}),                   # Kashika 1.4.51 pOravaM gAM yAcate
    ("BI.v3", "source", {5}, {3}),                    # Kashika 1.4.25 corebyo biBeti
    ("trE.v1", "source", {5}, {3}),                   # Kashika 1.4.25
    ("vi-ram.v1", "source", {5}, {3}),                # varttika on 1.4.24
    ("parA-ji.v1", "source", {5}, {3}),               # Kashika 1.4.26 aDyayanAt parAjayate
    ("vf.v10", "source", {5}, {3}),                   # Kashika 1.4.27 yaveByo gA vArayati
    ("A-gam.v1", "source", {5}, {3}),                 # Kashika 1.4.24 grAmAd AgacCati
    ("gam.v1", "place", {2, 4}, {3, 6}),              # Kashika 2.3.12
    ("aDi-SI.v2", "place", {2}, {7}),                 # Kashika 1.4.46 grAmam aDiSete
    ("aDi-As.v2", "place", {2}, {7}),                 # Kashika 1.4.46
    ("upa-vas.v1", "place", {2}, {3}),                # Kashika 1.4.48 grAmam upavasati senA
    ("smf.v1", "object", {2, 6}, {3}),                # Kashika 2.3.52 mAtuH smarati
    ("saha.ind", "companion", {3}, {6}),              # Kashika 2.3.19 putreRa saha
    ("vinA.ind", "other", {2, 3, 5}, {6}),            # Kashika 2.3.32
    ("namas.ind", "recipient", {4}, {2, 6}),          # Kashika 2.3.16 namo deveByaH
    ("svasti.ind", "recipient", {4}, {6}),            # Kashika 2.3.16
    ("uBayatas.ind", "place", {2}, {6}),              # varttika on 2.3.2
    ("upari.ind", "place", {6}, {3}),                 # Kashika 2.3.30
    ("anya.pron", "source", {5}, {3}),                # Kashika 2.3.29 anyo devadattAt
    ("tulya.adj", "relation", {3, 6}, {4}),           # Kashika 2.3.72
]


@pytest.mark.parametrize(("entry", "role", "right", "wrong"), STATED, ids=[f"{e}-{r}" for e, r, _, _ in STATED])
def test_stated_cases(entry: str, role: str, right: set[int], wrong: set[int]) -> None:
    accepted = accepted_cases(frames(entry), role)
    assert right <= accepted
    assert not wrong & accepted


@pytest.mark.parametrize(("entry", "role", "case"), [
    ("dA.v3", "recipient", 6),      # Speijer 129-132: genitive for dative; not in the Kashika
    ("gam.v1", "place", 7),         # Speijer 134: locative of the goal
    ("BI.v3", "source", 6),         # Speijer 126
])
def test_usage_outside_the_rule_is_marked(entry: str, role: str, case: int) -> None:
    """Found in texts, so the checker may not call it an error; not in the rule, so the composer must not offer it first."""
    marked = [f for f in frames(entry) if f.role == role and case in f.cases]
    assert marked and all(f.status != "rule" for f in marked)
    first = next(f for f in frames(entry) if f.role == role)
    assert first.status == "rule" and first.cases[0] != case


def test_passive_moves_agent_and_object() -> None:
    """Kashika 3.4.69 and 2.3.1: gacCati grAmaM devadattaH, gamyate grAmo devadattena."""
    passive = frames("dA.v3", voice="passive")
    assert next(f for f in passive if f.role == "agent").cases == [3]
    assert next(f for f in passive if f.role == "object").cases == [1]
    assert next(f for f in passive if f.role == "recipient").cases[0] == 4


def test_frames_of_one_voice() -> None:
    """Speijer 59: virudhyate SatruRA; Vaidya, article ruD: viruRadDi is to obstruct, to oppose, with an object."""
    listed = frames("vi-ruD.v7")
    assert [f.cases for f in listed if f.role == "companion" and f.voice == "passive"] == [[3]]
    assert [f.cases for f in listed if f.role == "object" and f.voice is None] == [[2]]
    active, passive = frames("vi-ruD.v7", voice="active"), frames("vi-ruD.v7", voice="passive")
    assert {f.role for f in active} == {"agent", "object"}
    assert accepted_cases(passive, "companion") == {3} and accepted_cases(passive, "object") == {1}
    assert accepted_cases(passive, "agent") == {1, 3}      # who quarrels, or who obstructs


def test_class_four_forms_are_active() -> None:
    """yujyate of class 4 is no passive, so its frame must not be tied to the passive."""
    assert all(f.voice is None for f in frames("yuj.v4"))
    assert any(f.voice == "passive" for f in frames("yuj.v7"))


def test_causative_of_going_and_cooking() -> None:
    """Kashika 1.4.52: gamayati mARavakaM grAmam, but pAcayaty odanaM devadattena."""
    assert accepted_cases(frames("gam.v1", derived="causative"), "object") == {2}
    assert accepted_cases(frames("pac.v1", derived="causative"), "other") == {3}


def test_a_prefix_is_never_ignored_silently() -> None:
    assert frame_sets("pra-dA.v3")[0].basis == "root"
    unknown = frame_sets("sam-A-ruh.v1")[0]
    assert unknown.basis == "unknown" and unknown.note
    assert [f.role for f in unknown.frames] == ["agent"]
    default = frame_sets("lih.v2")[0]
    assert default.basis == "default" and default.note


def test_words_that_govern_nothing() -> None:
    assert frames("ca.ind") == [] and frame_sets("Palam.n") == []


def test_rule_lookup() -> None:
    assert rule("1.4.33").sutra.slp1 == "rucyarTAnAM prIyamARaH"
    assert rule("6.1.103").id == "noun.a"                  # explained on a neighbour's card
    assert rule("hindi.gender").id == "gender.hindi"
    assert rule("9.9.9") is None and rule("no.such-rule") is None
    assert {c.level for c in rules()} == {1, 2, 3, 4, 5}
    assert all(c.level == 1 for c in rules(1))
    assert set(rule_ids()) < set(rule_ids(covered=True))


def test_false_friends() -> None:
    assert "novel" in false_friend("upanyAsa").en
    assert false_friend("gfha") is None


def test_grammar_half_works_without_the_texts_half() -> None:
    code = "import sys; sys.modules['sanstok.library.texts'] = None; from sanstok import library; assert library.rule('1.4.33') and library.frames('ruc.v1')"
    subprocess.run([sys.executable, "-c", code], check=True)


def test_lookups_are_fast() -> None:
    rule("1.4.33"), frames("ruc.v1")
    start = time.perf_counter()
    for _ in range(1000):
        rule("1.4.33"), frames("ruc.v1")
    assert time.perf_counter() - start < 1

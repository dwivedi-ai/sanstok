"""Causatives and other derived verbs.

The cases come from research note 06, section 4 (its causative rows) and section 1 on 1.4.52-53. Not covered: whether the
person of a causative nobody studied takes the instrumental or the accusative; the frame then says "disputed".
"""
from __future__ import annotations

import pytest
from rule_files import ROOT, load

from sanstok.library import accepted_cases, frame_sets, frames

ROWS = [
    # verb, role, cases the note gives, a case it excludes
    ("dfS.v1", "recipient", {2, 4, 6}, 7),        # darSayati hariM BaktAn; rAmAya adarSayat
    ("Sru.v1", "recipient", {2, 4, 6}, 7),        # aSrAvayat parizadAn kaTAm
    ("Sru.v5", "recipient", {2, 4, 6}, 7),        # the class Western dictionaries give
    ("gam.v1", "object", {2}, 4),
    ("buD.v4", "object", {2}, 4),
    ("aDi-i.v2", "object", {2}, 4),
    ("Buj.v7", "object", {2}, 3),
    ("pA.v1", "object", {2}, 3),
    ("As.v2", "object", {2}, 3),
    ("KAd.v1", "other", {3}, 2),                  # the exception among verbs of eating
    ("ad.v2", "other", {3}, 2),
    ("Bakz.v10", "other", {2, 3}, 4),
    ("pac.v1", "other", {3}, 2),
    ("kf.v8", "other", {2, 3}, 4),
    ("hf.v1", "other", {2, 3}, 4),
    ("nI.v1", "other", {2, 3}, 4),
    ("vah.v1", "other", {2, 3}, 4),
    ("smf.v1", "other", {2, 3}, 4),
    ("aBi-vad.v1", "other", {2, 3}, 4),
    ("ni-vid.v2", "recipient", {4, 6}, 2),        # never two accusatives
    ("pra-iz.v4", "recipient", {6, 7}, 2),
    ("f.v1", "recipient", {4, 6}, 2),
    ("Df.v1", "recipient", {4}, 6),               # to owe
    ("A-ruh.v1", "place", {7}, 4),
    ("A-gam.v1", "source", {5}, 3),               # to learn from
    ("ni-vft.v1", "source", {5}, 3),
    ("vaYc.v10", "source", {5}, 3),
    ("sam-BU.v1", "other", {6, 7}, 2),
    ("sTA.v1", "place", {7}, 4),                  # Vaidya; DCS counts
]


@pytest.mark.parametrize(("verb", "role", "right", "wrong"), ROWS, ids=[f"{v}-{r}" for v, r, _, _ in ROWS])
def test_causative_rows(verb: str, role: str, right: set[int], wrong: int) -> None:
    accepted = accepted_cases(frames(verb, derived="causative"), role)
    assert right <= accepted and wrong not in accepted


def test_the_id_of_a_causative_in_the_vocabulary() -> None:
    """saH mahyam citram adarSayat: the picture in the accusative, the person in the dative."""
    show = frames("dfS.v1.2")
    assert accepted_cases(show, "object") == {2} and 4 in accepted_cases(show, "recipient")
    assert show == frames("dfS.v1", derived="causative") == frames("dfS.v1.2", derived="causative")
    assert not accepted_cases(frames("dfS.v1"), "recipient")


def test_derived_ids_are_those_of_the_vocabulary() -> None:
    import yaml
    found = {}
    for path in (ROOT / "content" / "glosses").glob("*.yaml"):
        for entry in yaml.load(path.read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))["entries"]:
            if entry["pos"] == "v" and entry["verb"].get("derived"):
                found[entry["id"]] = entry["verb"]["derived"]
    assert load("roots.yaml")["derived_ids"] == found


@pytest.mark.parametrize("derived", [None, ""])
def test_a_counter_alone_says_nothing(derived: str | None) -> None:
    """hA.v3.2 is another root than hA.v3, and kf.v8.4 is not in the vocabulary."""
    for entry_id in ("hA.v3.2", "kf.v8.4"):
        [one] = frame_sets(entry_id, derived=derived)
        assert one.basis == "unknown" and one.note and [f.role for f in one.frames] == ["agent"]
    assert frame_sets("kAraRa.n") and not frame_sets("kAraRa.n.2")      # cause; killing


@pytest.mark.parametrize(("verb", "derived"), [("kamp.v1", "causative"), ("lih.v2", "causative"), ("pra-dA.v3", "causative"),
                                               ("gam.v1", "desiderative"), ("lih.v2", "intensive")])
def test_no_error_from_a_derived_verb_nobody_studied(verb: str, derived: str) -> None:
    for one in frame_sets(verb, derived=derived):
        assert one.basis in {"default", "unknown"} and one.derived == derived
        assert all(f.status != "rule" for f in one.frames if f.role != "agent")

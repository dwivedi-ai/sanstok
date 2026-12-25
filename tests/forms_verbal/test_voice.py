"""Which endings a derived verb takes. The plain verb's `padas` must not decide it.

Sources: sutras 1.3.57-1.3.62, 1.3.74, 1.3.86-1.3.89 with the examples of the Kashika.
Not covered: the open group of 1.3.88 (causatives of verbs without an object whose doer is a living being).
"""

from __future__ import annotations

import pytest

from sanstok.contracts import VerbSpec
from sanstok.forms import conjugate, conjugate_cell

from verb_boxes import verb


def he(name: str, padas: tuple[str, ...]) -> dict[str, str]:
    """The "he" form of the present -> its status, asked with the `padas` of the plain verb, as the reader does."""
    return {f.text.slp1: f.status for f in conjugate_cell(verb(name, *padas), "lat", 3, 1)}


PADAS = [(), ("P",), ("A",), ("P", "A")]


@pytest.mark.parametrize("padas", PADAS)
@pytest.mark.parametrize("name, usual, rare", [
    ("jYA.9", "jijYAsate", "jijYAsati"), ("Sru.1", "SuSrUzate", "SuSrUzati"),
    ("smf.1", "susmUrzate", "susmUrzati"), ("dfS.1", "didfkzate", "didfkzati")])
def test_wanting_to_know_hear_remember_see(name, usual, rare, padas):
    """1.3.57. The other endings are met in the epics, so they are given too, marked rare and with a note."""
    spec = verb(f"{name}+desiderative", *padas)
    assert he(f"{name}+desiderative", padas) == {usual: "usual", rare: "rare"}
    assert conjugate_cell(spec, "lat", 3, 1)[0].text.slp1 == usual
    assert conjugate_cell(spec, "lat", 3, 1)[1].note
    assert conjugate(spec, "lat")[0].id == "lat.A.active"


@pytest.mark.parametrize("padas", PADAS)
@pytest.mark.parametrize("name, form", [("anu-jYA.9", "anujijYAsati"), ("prati-Sru.1", "pratiSuSrUzati"), ("A-Sru.1", "ASuSrUzati")])
def test_exceptions_with_a_prefix(name, form, padas):
    """1.3.58, 1.3.59."""
    assert he(f"{name}+desiderative", padas) == {form: "usual"}


@pytest.mark.parametrize("padas", PADAS)
@pytest.mark.parametrize("name, form", [
    ("As.2", "Asisizate"), ("SI.2", "SiSayizate"), ("ni-viS.6", "nivivikzate"),
    ("mf.6", "mumUrzati"), ("anu-kf.8", "anucikIrzati"), ("parA-kf.8", "parAcikIrzati")])
def test_desiderative_follows_its_verb(name, form, padas):
    """1.3.62 with the Kashika's examples; mumUrzati, because 1.3.61 gives mf the atmanepada in some tenses only."""
    assert he(f"{name}+desiderative", padas) == {form: "usual"}


@pytest.mark.parametrize("padas", PADAS)
@pytest.mark.parametrize("name, stem", [("praT.1", "praTaya"), ("kf.8", "kAraya"), ("pac.1", "pAcaya"), ("laB.1", "lamBaya"),
                                        ("vft.1", "vartaya"), ("pA.1", "pAyaya"), ("ruc.1", "rocaya"), ("nft.4", "nartaya")])
def test_causative_has_both(name, stem, padas):
    """1.3.74. The last three are saved from 1.3.87-88 by 1.3.89."""
    assert set(he(f"{name}+causative", padas).values()) == {"usual"}
    assert set(he(f"{name}+causative", padas)) == {f"{stem}ti", f"{stem}te"}


@pytest.mark.parametrize("padas", PADAS)
@pytest.mark.parametrize("name, form", [("buD.1", "boDayati"), ("yuD.4", "yoDayati"), ("naS.4", "nASayati"), ("jan.4", "janayati"),
                                        ("cal.1", "cAlayati"), ("As.2", "Asayati"), ("SI.2", "SAyayati")])
def test_causative_with_parasmaipada_only(name, form, padas):
    """1.3.86-88, the Kashika's examples; it has calayati, which stands second here because cAlayati is the usual form."""
    assert he(f"{name}+causative", padas)[form] == "usual"
    assert not [f for f, status in he(f"{name}+causative", padas).items() if f.endswith("te") and status != "rare"]


def test_padas_still_tell_which_root_is_meant():
    """aDIte 'studies' and aDyeti 'remembers' are two roots i; the first has aDyApayati, always parasmaipada (1.3.86)."""
    assert he("aDi-i.2+causative", ("A",)) == {"aDyApayati": "usual"}
    assert "aDyApayati" not in he("aDi-i.2+causative", ("P",))


def test_other_voice_can_be_asked_for():
    """janayate stands 24 times in the Digital Corpus of Sanskrit against 1.3.86, so whoever asks gets it, marked rare."""
    asked = conjugate_cell(verb("jan.4+causative"), "lat", 3, 1, pada="A")
    assert [(f.text.slp1, f.status) for f in asked] == [("janayate", "rare")] and asked[0].note


def test_plain_verb_still_listens():
    """For the plain verb the caller's `padas` count."""
    assert [t.id for t in conjugate(VerbSpec(root="kf", gana=8, padas=["A"]), "lat")] == ["lat.A.active"]

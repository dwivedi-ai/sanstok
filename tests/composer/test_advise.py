"""What to add, and putting a chosen form in. The expected sentences were worked out by hand from the rules named beside them.

Not covered: whether the first suggestions are the ones a teacher would choose; that is a matter of taste (see pairs.py).
"""

from __future__ import annotations

import time

import handmade
import pytest

from sanstok import dictionary, reader, sandhi
from sanstok.composer import CannotBuild, advise, insert_form, pairs
from sanstok.contracts import Advice, Features

SENTENCES = [
    "bAlakaH", "bAlakAH", "nadI", "aham", "bAlakaH dadAti .", "bAlakaH KAdati", "saH vanam gacCati .", "gfham gacCati", "aham paRqitaH",
    "bAlakaH Palam", "saH gfham gataH . saH KAdati .", "bAlakena Palam KAdyate", "sItA na gacCati", "mitram paSyati", "vane siMhaH asti",
    "bAlikA maDuram gAyati", "tvam kutra gacCasi ?", "bAlakO paWataH", "rAmaH sItA ca gacCataH", "saH pustakam apaWat",
]


@pytest.fixture(autouse=True)
def made_by_hand(monkeypatch):
    handmade.use(monkeypatch)


def ask(line: str, style: str = "simple", script: str = "devanagari") -> tuple[str, Advice]:
    text = handmade.write(line, style, script)
    return text, advise(text, len(text))


def joined(line: str, style: str = "simple") -> str:
    return handmade.write(line, style)


def style_seen(line: str, style: str) -> str:
    """The joining style a program can tell from the text: when nothing in it shows one, "lasting" is the default."""
    return next(s for s in ("lasting", "simple", "traditional") if joined(line, s) == joined(line, style))


def apply(text: str, edits) -> str:
    for e in sorted(edits, key=lambda e: -e.start):
        text = text[: e.start] + e.text + text[e.end :]
    return text


# ------------------------------------------------------------------ places

@pytest.mark.parametrize(("line", "role", "word"), [
    ("bAlakaH dadAti .", "agent", 0), ("bAlakaH dadAti .", "object", None), ("bAlakaH dadAti .", "recipient", None),
    ("rAmaH mitrAya Palam dadAti", "recipient", 1), ("rAmaH mitrAya Palam dadAti", "object", 2),
    ("saH vanam gacCati .", "place", 1), ("gfham gacCati", "agent", None), ("gfham gacCati", "place", 0),
    ("mama mAtA Bojanam pacati", "object", 2), ("saH gurum pfcCati", "object", 1), ("saH gurum pfcCati", "content", None),
    ("saH praSnam pfcCati", "content", 1), ("saH grAmam nayati", "place", 1), ("tvayA satyam uktam", "content", 1),
    ("bAlakena Palam KAdyate", "agent", 0), ("bAlakena Palam KAdyate", "object", 1),
    ("aSvaH SIGram DAvati", "manner", 1), ("adya saH gacCati", "time", 0), ("bAlakaH", "verb", None), ("aham paRqitaH", "predicate", 1),
])
def test_places(line, role, word):
    _, advice = ask(line)
    assert {s.role: s.filled_by for s in advice.slots}[role] == word


def test_needed_places_are_marked():
    """dA needs what is given and to whom (1.4.32, 2.3.13)."""
    needed = {s.role: s.cases for s in ask("bAlakaH dadAti .")[1].slots if s.required}
    assert needed["object"] == [2] and needed["recipient"] == [4]


# ------------------------------------------------------------------ suggestions

@pytest.mark.parametrize(("line", "wanted", "rule"), [
    ("bAlakaH", "bAlakaH gacCati", "agree.verb-subject"), ("bAlakAH", "bAlakAH gacCanti", "agree.verb-subject"),
    ("aham", "aham gacCAmi", "agree.verb-subject"), ("bAlakaH Palam", "bAlakaH Palam KAdati", "agree.verb-subject"),
    ("nadI", "nadI vahati", "agree.verb-subject"),
    ("bAlakaH KAdati", "bAlakaH Palam KAdati", "case.2"), ("bAlakaH dadAti .", "bAlakaH mitrAya dadAti .", "case.4"),
    ("gfham gacCati", "saH gfham gacCati", "agree.verb-subject"), ("gfham gacCati", "sA gfham gacCati", "agree.verb-subject"),
    ("sItA na gacCati", "sItA gfham na gacCati", "neg.na: na stays before the verb"),
    ("sItA na gacCati", "sItA SIGram na gacCati", "neg.na"),
    ("bAlakena Palam KAdyate", "bAlakena maDuram Palam KAdyate", "agree.adj-noun"),
    ("bAlakO paWataH", "bAlakO pustakam paWataH", "case.2"), ("bAlakAH", "sundarAH bAlakAH", "agree.adj-noun"),
    ("nadI", "sundarI nadI", "agree.adj-noun"), ("aham paRqitaH", "aham paRqitaH asmi", "be.copula"),
    ("saH pustakam apaWat", "hyaH saH pustakam apaWat", "order.adverb-time"),
    ("saH gfham gataH . saH KAdati .", "saH gfham gataH . tataH saH KAdati .", "order.connective"),
    ("gurave", "gurave dadAti", "case.4"), ("ete bAlakAH", "ete bAlakAH paWanti", "agree.verb-subject"),
    ("ete bAlakAH", "ete bAlakAH santi", "be.copula"), ("sA pustakam", "sA pustakam paWati", "agree.verb-subject"),
    ("mama mAtA Bojanam pacati", "mama mAtA uzRam Bojanam pacati", "agree.adj-noun"),
    ("mama mAtA Bojanam pacati", "mama mAtA gfhe Bojanam pacati", "case.7"), ("saH liKati", "saH patre liKati", "case.7"),
    ("aham patram liKAmi", "aham dIrGam patram liKAmi", "agree.adj-noun"), ("aham patram liKAmi", "aham mitrAya patram liKAmi", "case.4"),
    ("saH praSnam pfcCati", "saH gurum praSnam pfcCati", "case.2, two objects (1.4.51)"),
    ("saH gurum pfcCati", "saH gurum praSnam pfcCati", "case.2, two objects (1.4.51)"),
    ("saH jalam nayati", "saH jalam gfham nayati", "case.2, two objects (1.4.51)"), ("saH grAmam nayati", "saH jalam grAmam nayati", "the same"),
    ("saH mama mitram asti", "saH mama priyam mitram asti", "agree.adj-noun"), ("sA SrAntA asti", "adya sA SrAntA asti", "order.adverb-time"),
    ("bAlikA maDuram gAyati", "bAlikA gfhe maDuram gAyati", "order.manner"),
])
def test_suggests(line, wanted, rule):
    text, advice = ask(line)
    assert joined(wanted, style_seen(line, "simple")) in {apply(text, s.edits) for s in advice.suggestions}


@pytest.mark.parametrize("style", ["simple", "lasting", "traditional"])
@pytest.mark.parametrize("line", SENTENCES)
def test_edits_give_the_result(line, style):
    text, advice = ask(line, style)
    for s in advice.suggestions:
        assert s.result in apply(text, s.edits)
        assert s.why.hi and s.why.en
        assert s.entry_id and dictionary.get(s.entry_id)


@pytest.mark.parametrize("line", SENTENCES)
def test_forms_are_in_the_dictionary_with_these_features(line):
    """A second opinion: the list of forms, made without the composer, knows each form in the same case, number and person."""
    for s in ask(line)[1].suggestions:
        f = s.features
        if f.pos == "ind":
            continue
        known = [a.features for a in dictionary.lookup_form(s.text.slp1) if a.entry_id == s.entry_id]
        assert any((k.case, k.number, k.person, k.lakara) == (f.case, f.number, f.person, f.lakara) for k in known), s.text.slp1


def test_needs_come_first():
    """The verb cannot do without its object, so that is offered before anything else."""
    assert ask("bAlakaH KAdati")[1].suggestions[0].features.case == 2


def test_no_object_for_an_ambiguous_word():
    """mitram paSyati: "the friend sees" or "sees the friend". Neither a subject nor an object is offered."""
    assert not {(s.features.case, s.entry_id) for s in ask("mitram paSyati")[1].suggestions} & {(1, "bAlaka.n"), (2, "candra.n")}


@pytest.mark.parametrize(("line", "unwanted", "why"), [
    ("saH paWitum icCati", "saH paWitum jalam icCati", "to read is what he wants"), ("tvam kutra gacCasi", "atra tvam kutra gacCasi", "where is already asked"),
    ("saH paWitum icCati", "saH paWitum SIGram icCati", "wishing is not done quickly"), ("sA pustakam", "sA pustakam asti", "tat pustakam"),
    ("mama mAtA Bojanam pacati", "mama mAtA Bojanam odanam pacati", "rice is food"), ("mama mAtA Bojanam pacati", "mama mAtA Bojanam annam pacati", "the same"),
    ("mama mAtA Bojanam pacati", "mama mAtA vane Bojanam pacati", "she cooks at home"), ("saH liKati", "saH vane liKati", "on what?"),
    ("saH saMskftam vadati", "saH mahat saMskftam vadati", "a language is not big"), ("aham patram liKAmi", "aham viSAlam patram liKAmi", "a letter is long"),
    ("saH mama mitram asti", "pratidinam saH mama mitram asti", "a friend not only every day"),
    ("saH mama mitram asti", "saH mama mitram SIGram asti", "nor quickly"), ("saH mama mitram asti", "atra saH mama mitram asti", "nor only here"),
    ("jalam SItalam asti", "uzRam jalam SItalam asti", "it is cold"), ("siMhaH", "siMhaH paWati", "lions do not read"),
    ("saH praSnam pfcCati", "saH mArgam praSnam pfcCati", "both are what one asks"), ("rAmeRa", "rAmeRa gacCati", "by Rama goes"), ("saH satyam vadati", "saH Svetam satyam vadati", "a truth is not white"),
])
def test_does_not_suggest(line, unwanted, why):
    text, advice = ask(line)
    assert joined(unwanted, style_seen(line, "simple")) not in {apply(text, s.edits) for s in advice.suggestions}


PLAIN = [
    "mama mAtA Bojanam pacati", "aham patram liKAmi", "saH saMskftam vadati", "saH kAryam karoti", "sA gItam gAyati", "bAlakaH pustakam paWati",
    "saH candram paSyati", "aham jalam pibAmi", "saH satyam vadati", "vayam nadIm paSyAmaH", "saH Danam laBate", "saH putram rakzati",
]


@pytest.mark.parametrize("line", PLAIN)
def test_no_second_object(line):
    """None of these verbs takes two (the list of 1.4.51 has others), so nothing more is offered in the second case but an adjective."""
    added = [s for s in ask(line)[1].suggestions if s.features.case == 2]
    assert all(s.features.pos == "adj" for s in added)


def test_nothing_twice():
    results = [s.result for s in ask("bAlakaH dadAti .")[1].suggestions]
    assert len(results) == len(set(results))


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_page(text):
    advice = advise(text, 0)
    assert [s.role for s in advice.slots] == ["agent", "verb"] and advice.suggestions


def test_beyond_us():
    assert ask("yadA saH gacCati tadA aham paWAmi")[1] == Advice(slots=[], suggestions=[])


def test_the_sentence_at_the_cursor():
    text = handmade.write("saH gfham gataH . bAlakaH KAdati .", "simple")
    first, second = advise(text, 2), advise(text, len(text) - 3)
    assert "KAd.v1" not in {s.entry_id for s in first.suggestions}
    assert joined("bAlakaH Palam KAdati") in " ".join(s.result for s in second.suggestions)


def test_curated_words_exist():
    tables = (pairs.OBJECTS, pairs.GOALS, pairs.PLACES, pairs.MEANS, pairs.HERE, pairs.HOW, pairs.DOERS_OF, pairs.DOES, pairs.FOOD_OF, pairs.HOME_OF,
              pairs.ADJECTIVES)
    ids = {i for table in tables for key, group in table.items() for i in (key, *group)}
    ids |= {i for verb, groups in pairs.TWO_OBJECTS.items() for group in groups for i in (verb, *group)}
    ids |= {i for group in pairs.BY_CASE.values() for i in group} | {*pairs.TODAY.values(), *pairs.LINKS, *pairs.PASSING, *pairs.SURFACES}
    ids |= {*pairs.RECEIVERS, *pairs.DOERS, *pairs.PERSONS_DO, *pairs.ANIMALS_DO, *pairs.DONE_TO_BEINGS, *pairs.DONE_TO_THINGS, *pairs.ANYWHERE}
    ids |= {*pairs.DAILY, *pairs.ALWAYS, *pairs.LASTING, *pairs.NO_ONE_DOES, *pairs.TAKE_A_RECEIVER, "idAnIm.ind", "pratidinam.ind", "sadA.ind", "tadA.ind"}
    assert [i for i in sorted(ids) if dictionary.get(i) is None] == []


# ------------------------------------------------------------------ putting a form in

def put(line: str, before: str, entry_id: str, style: str = "lasting", script: str = "devanagari", **features):
    """Insert just before the text of the word `before` ("" for the end)."""
    text = handmade.write(line, style, script)
    word = next((w for s in reader.read(text).sentences for w in s.words if w.text.slp1 == before), None)
    cursor = word.start if word else len(text)
    found = insert_form(text, cursor, entry_id, Features(**features))
    assert apply(text, found.edits) == found.result
    return found.result


@pytest.mark.parametrize("style", ["simple", "lasting", "traditional"])
@pytest.mark.parametrize(("line", "before", "entry_id", "features", "wanted"), [
    ("bAlakaH gacCati", "gacCati", "vana.n", dict(pos="n", case=2, number=1), "bAlakaH vanam gacCati"),
    ("bAlakaH gacCati", "bAlakaH", "adya.ind", dict(pos="ind"), "adya bAlakaH gacCati"),
    ("bAlakaH gacCati", "", "sma.ind", dict(pos="ind"), "bAlakaH gacCati sma"),
    ("saH asti", "asti", "vIra.n", dict(pos="n", case=1, number=1), "saH vIraH asti"),
    ("rAmaH paSyati .", "paSyati", "nadI.n", dict(pos="n", case=2, number=3), "rAmaH nadIH paSyati ."),
    ("bAlakaH gfham", "", "gam.v1", dict(pos="v", lakara="lan", person=3, number=1), "bAlakaH gfham agacCat"),
    ("bAlakaH gacCati", "gacCati", "gE.v1", dict(pos="v", krt="at", gender="m", case=1, number=1), "bAlakaH gAyan gacCati"),
    ("bAlakaH gacCati", "gacCati", "KAd.v1", dict(pos="v", krt="tva"), "bAlakaH KAditvA gacCati"),
])
def test_insert(line, before, entry_id, features, wanted, style):
    assert put(line, before, entry_id, style, **features) == joined(wanted, style_seen(line, style))


def test_insert_keeps_roman_letters():
    assert put("bAlakaH gacCati", "gacCati", "vana.n", "simple", "iast", pos="n", case=2, number=1) == "bālakaḥ vanaṃ gacchati"


def test_keeps_the_person_s_own_way_of_writing():
    """A final M is not our spelling, but it is common; the letters that are there stay as they are."""
    text = "बालकः पुस्तकं"
    assert text not in handmade._made
    handmade._made[text] = handmade._made[handmade.write("bAlakaH pustakam", "simple")].model_copy(update={"text": text})
    results = {apply(text, s.edits) for s in advise(text, len(text)).suggestions}
    assert "बालकः पुस्तकं पठति" in results and "बालकः उत्तमं पुस्तकं" in results


def test_insert_into_an_empty_page():
    assert insert_form("", 0, "vana.n", Features(pos="n", case=7, number=1)).result == "वने"


@pytest.mark.parametrize(("entry_id", "features"), [
    ("vana.n", dict(pos="n", case=2)), ("gam.v1", dict(pos="v", lakara="lat")), ("nosuchword.n", dict(pos="n", case=1, number=1)),
    ("vana.n", dict(pos="n", case=2, number=1, gender="f")),
])
def test_insert_refuses(entry_id, features):
    text = handmade.write("bAlakaH gacCati")
    with pytest.raises(CannotBuild):
        insert_form(text, 0, entry_id, Features(**features))


def test_insert_outside_the_text():
    with pytest.raises(CannotBuild):
        insert_form("", 5, "vana.n", Features(pos="n", case=2, number=1))


def test_speed():
    texts = [handmade.write(s) for s in SENTENCES]
    for t in texts:
        advise(t, len(t))
    slowest = 0.0
    for t in texts:
        start = time.perf_counter()
        advise(t, len(t))
        insert_form(t, len(t), "vana.n", Features(pos="n", case=2, number=1))
        slowest = max(slowest, time.perf_counter() - start)
    assert slowest < 0.1


def test_sandhi_is_the_one_of_the_joining_module():
    """`handmade.write` and the composer share `sandhi.link`; this only guards the notation of the tables above."""
    assert sandhi.link(["bAlakaH", "vanam", "gacCati"], None, "lasting").text == "bAlako vanaM gacCati"

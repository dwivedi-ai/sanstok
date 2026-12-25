"""The same with the real reader, on text as a learner types it. Expected results are worked out by hand from the rules.

These depend on the reader's data, so they are left out when it has not been built. A change that is missing here is not
wrong, only unhelpful; a wrong result is the thing to fear, so `test_never_wrong` lists what must not come out.
"""

from __future__ import annotations

import time

import pytest

from sanstok import reader
from sanstok.composer import advise, changes
from sanstok.paths import MissingData


@pytest.fixture(scope="module", autouse=True)
def data():
    try:
        reader.read("बालकः पठति")
    except MissingData as no:
        pytest.skip(str(no))


@pytest.mark.parametrize(("text", "change", "wanted"), [
    ("बालकः पुस्तकं पठति।", "past", "बालकः पुस्तकम् अपठत्।"),
    ("बालकः पुस्तकं पठति।", "passive", "बालकेन पुस्तकं पठ्यते।"),
    ("बालकः पुस्तकं पठति।", "many", "बालकाः पुस्तकं पठन्ति।"),
    ("सुन्दरी बालिका गायति", "two", "सुन्दर्यौ बालिके गायतः"),
    ("सुन्दरी बालिका गायति", "many", "सुन्दर्यो बालिका गायन्ति"),
    ("अहं पण्डितः", "past", "अहं पण्डित आसम्"),
    ("अहं पण्डितः", "he", "स पण्डितः"),
    ("त्वं कुत्र गच्छसि?", "respectful", "भवान् कुत्र गच्छति?"),
    ("सः मां पश्यति", "passive", "तेन अहं दृश्ये"),
    ("त्वया पत्रं लिखितम्", "active", "त्वं पत्रं लिखितवान्"),
    ("बालकाः क्रीडन्ति", "passive", "बालकैः क्रीड्यते"),
    ("वने सिंहः अस्ति", "many", "वने सिंहाः सन्ति"),
    ("मम पुस्तकम् अस्ति", "negative", "मम पुस्तकं नास्ति"),
    ("मीरा मम मित्रम्", "past", "मीरा मम मित्रम् आसीत्"), ("मीरा मम मित्रम्", "negative", "मीरा न मम मित्रम्"),
    ("bālakaḥ vanaṃ gacchati", "future", "बालकः वनं गमिष्यति"),
])
def test_change(text, change, wanted):
    found = {c.id: c.result.deva for c in changes(text)}
    assert found.get(change, "").replace(" ।", "।").replace(" ?", "?") == wanted


@pytest.mark.parametrize(("text", "change", "wanted"), [
    ("अहं प्रसन्ना अभवम्", "he", "sA prasannA aBavat"), ("अहं प्रसन्ना अभवम्", "masculine", "ahaM prasannaH aBavam"),
    ("अहं बालिका अस्मि", "he", "sA bAlikA asti"), ("त्वं सुन्दरी असि", "respectful", "BavatI sundarI asti"),
    ("अहं शिक्षकः अस्मि", "feminine", "ahaM SikzikA asmi"),
    ("अहं क्षुधितः अस्मि", "past", "ahaM kzuDitaH Asam"), ("अहं श्रान्ता अस्मि", "future", "ahaM SrAntA BavizyAmi"),
    ("सः क्रुद्धः अस्ति", "past", "saH krudDaH AsIt"), ("वनानि रमणीयानि सन्ति", "past", "vanAni ramaRIyAni Asan"),
    ("कुशली अस्मि", "past", "kuSalI Asam"), ("कुशली भवति", "i", "kuSalI BavAmi"),    # not "aham BavAmi"
    ("अहं भोजनं करोमि", "he", "saH BojanaM karoti"),
    ("सीता वनं गता आसीत्", "present", "sItA vanaM gacCati"),                      # but gatA AsIt is a deed
])
def test_predicate_tells_who_speaks_and_how_one_is(text, change, wanted):
    """asmad and yuzmad show no gender (note 03, Linganusasana 184), so the word said of them must. SrAnta, kzuDita, prIta and
    the like say how one is and stand with "be" in any tense: DCS prItaH asmi 70, aBavat 15, BavizyAmi 2; kzuDitaH aBavat."""
    assert {c.id: c.result.slp1 for c in changes(text, "simple")}.get(change) == wanted


@pytest.mark.parametrize(("text", "wanted"), [
    ("अहं गृहं गच्छामि। अहं भोजनं खादामि।", "ahaM gfhaM gatvA BojanaM KAdAmi."),       # 3.4.21: one doer, the earlier action in -tvA
    ("रामः रावणम् अहन्। रामः सीताम् आनयत्।", "rAmaH rAvaRaM hatvA sItAm Anayat."),
    ("छात्राः पुस्तकं पठन्ति। छात्राः लिखन्ति।", "CAtrAH pustakaM paWitvA liKanti."),
    ("अहं तम् अपश्यम्। अहं प्रसन्नः अभवम्।", "ahaM taM dfzwvA prasannaH aBavam."),
])
def test_two_made_one(text, wanted):
    assert [c.result.slp1 for c in changes(text, "simple")] == [wanted]


@pytest.mark.parametrize(("text", "change", "wanted"), [
    ("पक्षिण आकाश उड्डीयन्ते", "one", "pakzyAkASa uqqIyate"),                      # AkASe, "in the sky", not "O sky"
    ("तव पत्रं लब्ध्वाहं प्रसन्नाभवम्", "he", "tava patraM labDvA sA prasannABavat"),    # prasannA aBavam, not a compound
])
def test_joined_text(text, change, wanted):
    assert {c.id: c.result.slp1 for c in changes(text, "traditional")}.get(change) == wanted


@pytest.mark.parametrize(("text", "change"), [
    ("मा शुचः", "present"), ("मा शुचः", "positive"),       # by its form from Sucyati "decays"; the learner means Socati "grieves"
    ("पक्ष्याकाश उड्डयते", "two"),                         # "in the bird sky they two fly"
    ("रात्रौ आकाशे तारकाः प्रकाशन्ते", "i"), ("पत्नी पतिं पृच्छति", "masculine"),
    ("कति बालकाः सन्ति?", "one"), ("कति बालकाः सन्ति?", "question"), ("कीदृशं गृहम् अस्ति?", "question"),
    ("मम मित्रे आगच्छतः", "one"),                          # two friends, or someone coming to a friend
    ("यदा सः गच्छति तदा अहं पठामि", "past"), ("मित्रं पश्यति", "passive"), ("मया ग्रामः गन्तव्यः", "past"),
    ("तस्मै मोदकः रोचते", "passive"), ("फलानि पतन्ति", "i"), ("रामः गच्छति", "many"),
    ("बालका मम मित्राणि", "past"), ("मित्रं जानाति", "two"),
])
def test_never_wrong(text, change):
    assert change not in {c.id for c in changes(text)}


@pytest.mark.parametrize(("text", "question"), [("सः गृहे लिखति", "कहाँ?"), ("सः पत्रे लिखति", "किस पर?"), ("सः लिखति", "किस पर?")])
def test_asks_what_is_answered(text, question):
    assert next(s for s in advise(text, len(text)).slots if s.role == "place").question.hi == question


@pytest.mark.parametrize(("text", "wanted", "unwanted"), [
    ("मम माता भोजनं पचति", {"मम माता उष्णं भोजनं पचति", "मम माता गृहे भोजनं पचति"}, {"ओदनं", "अन्नं", "वने", "नगरे"}),
    ("अहं पत्रं लिखामि", {"अहं दीर्घं पत्रं लिखामि", "अहं मित्राय पत्रं लिखामि"}, {"विशालं", "वने", "वाक्यं"}),
    ("सः लिखति", {"सः पत्रं लिखति", "सः पत्रे लिखति"}, {"वने", "नगरे", "गृहे"}),
    ("सः संस्कृतं वदति", {"सः संस्कृतं शनैः वदति"}, {"महत्", "उत्तमं", "विशालं", "सत्यं", "वने"}),
    ("सः मम मित्रम् अस्ति", {"सः मम प्रियं मित्रम् अस्ति"}, {"प्रतिदिनं", "सदा", "अद्य", "शीघ्रं", "शीघ्रम्", "शनैः", "अत्र", "तत्र"}),
    ("सः गुरुं पृच्छति", {"सः गुरुं प्रश्नं पृच्छति"}, {"पितरं"}),
    ("सः मया सह वदति", {"सः मया सह सत्यं वदति"}, set()),                          # saha stays right behind its noun (2.3.19)
    ("सुखिनी अस्ति", {"सा सुखिनी अस्ति"}, {"सः", "बालकः"}), ("कुशली भवति", {"स कुशली भवति"}, {"सा", "बालिका"}),
    ("तस्य नाम देवदत्तः", set(), {"गच्छति", "वदति"}), ("देवाय नमः", set(), {"ददाति", "कथयति"}),   # whole sentences without a verb
    ("मम मित्रम् अत्र अब्रवम्मत्", set(), {"गच्छति", "वदति"}),                         # the last word, unknown, may be the verb
])
def test_suggestions_a_beginner_may_copy(text, wanted, unwanted):
    results = {s.result for s in advise(text, len(text)).suggestions}
    assert wanted <= results
    assert not unwanted & {word for result in results for word in result.split()}


def test_speed_once_read():
    """The reader's own time on a sentence it has not seen is not the composer's."""
    texts = ["बालकः पुस्तकं पठति।", "सः पुत्रेण सह ग्रामं गच्छति", "सुन्दरी बालिका गायति"]
    for t in texts:
        changes(t), advise(t, len(t))
    for t in texts:
        start = time.perf_counter()
        changes(t)
        middle = time.perf_counter()
        advise(t, len(t))
        assert middle - start < 0.1 and time.perf_counter() - middle < 0.1


def test_a_beginner_sees_the_plural():
    """Joined, "the girls sing" is bAlikA gAyanti and looks like one girl. The learner's own style decides where the text cannot."""
    from sanstok.composer import advise, apply_change
    assert apply_change("बालिका गायति", "many", "simple").result.slp1 == "bAlikAH gAyanti"
    assert apply_change("बालिका गायति", "many").result.slp1 == "bAlikA gAyanti"
    assert apply_change("बालिका मधुरं गायति", "many", "simple").result.slp1 == "bAlikAH maDuraM gAyanti"
    assert apply_change("कविर्गीतं गायति", "many", "simple").result.slp1 == "kavayo gItaM gAyanti", "a text that shows its style keeps it"
    text = "बालिका गायति"
    simple = [s.result for s in advise(text, len(text), "simple").suggestions]
    assert "बालिका उच्चैः गायति" in simple and "बालिका उच्चैर्गायति" not in simple


@pytest.mark.parametrize("before, after", [("बालिका गायति।", "बालिका अगायत्।"), ("बालिका गायति ।", "बालिका अगायत् ।"),
                                           ("बालिका गायति", "बालिका अगायत्")])
def test_the_full_stop_stands_as_the_person_wrote_it(before, after):
    from sanstok.composer import apply_change
    assert apply_change(before, "past", "simple").result.deva == after


@pytest.mark.parametrize("text", ["त्वं कुत्र गच्छसि", "अहं तत्र गच्छामि", "मम मित्रम् अत्र आगच्छति"])
def test_here_and_where_answer_the_question_of_place(text):
    assert "place" not in {s.role for s in advise(text, len(text)).slots if s.filled_by is None}


@pytest.mark.parametrize(("text", "result"), [
    ("बालकः पुस्तकं", "बालकः पुस्तकम् आनयति"),                 # 8.3.23: M only before a consonant
    ("बालकः पुस्तकं", "बालकः पुस्तकं पठति"),
])
def test_m_of_the_word_before_follows_the_new_word(text, result):
    found = next(s for s in advise(text, len(text)).suggestions if s.result == result)
    edit = found.edits[0]
    assert text[: edit.start] + edit.text + text[edit.end :] == result

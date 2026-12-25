"""The first slips of somebody who thinks in Hindi, and correct sentences that look like them.

The sentences are made for this test after the rule cards agree.verb-subject, agree.and, agree.adj-noun, hindi.ne, voice.passive,
tense.lan, tense.lrt, tense.sma and case.word-frame. They are plain and short; the tests say nothing about how often such a slip is
seen in long or literary sentences, nor about subjects that are left out over several sentences.
"""

import pytest

from sanstok.checker import check


def remarks(text: str) -> list[tuple[str, str]]:
    return [(d.level, d.code) for d in check(text).diagnostics if d.level in ("error", "check")]


def corrections(text: str) -> list[str]:
    return [f.result for d in check(text).diagnostics if d.level in ("error", "check") for f in d.fixes]


@pytest.mark.parametrize("wrong, right", [
    # the only possible doer is plural
    ("बालिकाः गायति", "बालिकाः गायन्ति"),
    ("महिलाः वदति", "महिलाः वदन्ति"),
    ("मम मित्राणि गच्छति", "मम मित्राणि गच्छन्ति"),
    ("लताः पतति", "लताः पतन्ति"),
    ("नद्यः वहति", "नद्यः वहन्ति"),
    ("जनाः वदति", "जनाः वदन्ति"),
    # said of a man or a woman in the other gender
    ("मम पिता वृद्धा अस्ति", "मम पिता वृद्धः अस्ति"),
    ("माता वृद्धः अस्ति", "माता वृद्धा अस्ति"),
    ("पुत्री चतुरः अस्ति", "पुत्री चतुरा अस्ति"),
    ("मम भ्राता सुन्दरी अस्ति", "मम भ्राता सुन्दरः अस्ति"),
    ("सुन्दरं बालिका हसति", "सुन्दरी बालिका हसति"),
    # yesterday and tomorrow
    ("वयं ह्यः विद्यालयं गच्छामः", "वयं ह्यः विद्यालयम् अगच्छाम"),
    ("ह्यः अहं पुस्तकं पठामि", "ह्यः अहं पुस्तकम् अपठम्"),
    ("सः श्वः अगच्छत्", "सः श्वः गमिष्यति"),
    ("श्वः वयं नगरम् अगच्छाम", "श्वः वयं नगरं गमिष्यामः"),
    # the Hindi "of" before a word that rules another case
    ("नगरस्य परितः वनम् अस्ति", "नगरं परितः वनम् अस्ति"),
    ("ग्रामस्य सर्वतः वृक्षाः सन्ति", "ग्रामं सर्वतः वृक्षाः सन्ति"),
    ("ग्रामस्य उभयतः नदी वहति", "ग्रामम् उभयतः नदी वहति"),
    ("रामस्य विना सीता न जीवति", "रामेण विना सीता न जीवति"),
    ("गृहस्य प्रति गच्छामि", "गृहं प्रति गच्छामि"),
    # the Hindi "ne"
    ("मया पुस्तकम् अपठत्", "मया पुस्तकं पठितम्"),
    ("मया पुस्तकम् अपठत्", "अहं पुस्तकम् अपठम्"),
    ("तेन गृहं गच्छति", "सः गृहं गच्छति"),
    ("बालकेन फलं खादति", "बालकेन फलं खाद्यते"),
    ("रामेण पत्रं लिखति", "रामः पत्रं लिखति"),
    # several doers
    ("रामः सीता च गच्छति", "रामः सीता च गच्छतः"),
    ("अहं त्वं च गच्छामि", "अहं त्वं च गच्छावः"),
    ("त्वं सः च गच्छसि", "त्वं सः च गच्छथः"),
    ("माता पिता च आगच्छति", "माता पिता च आगच्छतः"),
])
def test_the_slip_is_seen_and_put_right(wrong, right):
    assert remarks(wrong)
    assert right in corrections(wrong)
    assert not remarks(right)


@pytest.mark.parametrize("text", [
    "मम पिता वृद्धा अस्ति", "वयं ह्यः विद्यालयं गच्छामः", "मया पुस्तकम् अपठत्", "रामः सीता च गच्छति", "नगरस्य परितः वनम् अस्ति", "बालिकाः गायति",
])
def test_a_slip_with_a_second_reading_is_only_asked_about(text):
    assert {level for level, _ in remarks(text)} == {"check"}


@pytest.mark.parametrize("text", [
    # patanti, gacCataH, gacCati as participles beside another verb
    "बालिका पतन्ति फलानि पश्यति", "सा पतन्ति पत्राणि पश्यति", "बालकः गच्छन्ति यानानि पश्यति", "माता हसन्ति अपत्यानि पश्यति",
    "फलानि पतन्ति बालिका पश्यति", "पिता क्रीडतः पुत्रान् पश्यति", "माता गायतः बालकान् शृणोति", "गच्छतः नरस्य छाया पतति",
    "रुदतः बालकस्य अश्रूणि पतन्ति", "पठतः छात्रस्य पुस्तकं पतति", "पितरि गच्छति बालकः रोदिति", "वने गच्छति रामे सीता रोदिति",
    "गच्छति काले सः वृद्धः अभवत्", "मेघे वर्षति मयूरः नृत्यति",
    # the same forms as verbs
    "बालकाः फलानि खादन्ति सा पश्यति", "बालकौ पठतः बालिके लिखतः", "बालकः पठति बालिका लिखति", "रामः सीता च गच्छतः लक्ष्मणः पश्यति",
    # right sentences that the reader finds hard
    "सीता राधा च फले खादतः", "एते गृहे विशाले स्तः",
    # near neighbours of the slips above
    "पुस्तकानि पठति", "मम माता गुरुः अस्ति", "मम भार्या मम मित्रम् अस्ति", "पितरः वृद्धाः सन्ति", "मधुरं बालिका गायति",
    "वयं ह्यः विद्यालयं गच्छामः स्म", "श्वः अहं नगरं गच्छामि", "अद्य सः अगच्छत्", "नगरं परितः वनम् अस्ति", "नगरस्य वनं सुन्दरम् अस्ति",
    "हस्तेन फलं खादति", "रामः हस्तेन फलं खादति", "तेन सह गृहं गच्छति", "मया पुस्तकं पठ्यते", "रामः सीता वा गच्छति", "रामः सीतया सह गच्छति",
])
def test_correct_look_alikes_draw_no_remark(text):
    assert remarks(text) == []


@pytest.mark.parametrize("text", ["बालिका पठन्ति बालकः लिखति", "सः पठन्ति सा लिखति", "अहं पठति सः लिखति"])
def test_two_verbs_do_not_hide_a_mistake(text):
    assert "error" in {level for level, _ in remarks(text)}


@pytest.mark.parametrize("text", ["सत्यमेव जयते नानृतम्।", "सत्यमेव जयते नानृतं", "सत्यम् एव जयते नानृतम्"])
def test_a_line_of_the_library_is_left_alone(text):
    """However it is spaced; with its sandhi undone it is the writer's own sentence, and that case is not tested here."""
    assert remarks(text) == []

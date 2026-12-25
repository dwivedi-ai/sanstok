"""The one law: correct Sanskrit is never called wrong.

Accepted lesson answers, the placement check, the examples on rule cards and the examples printed in notes 06 and 07 must
pass without an `error`, and so must a sample of real prose and verse. A question (`check`) is allowed: it shows both views.
Not covered: text by living authors, Vedic, and whether the questions asked are useful ones.
"""

from __future__ import annotations

import pytest
from material import answers, card_examples, pairs, printed

from sanstok import corpus
from sanstok.checker import check
from sanstok.text import deva


def accused(texts: list[str]) -> list[tuple[str, str]]:
    return [(t, d.code) for t in texts for d in check(t).diagnostics if d.level == "error"]


def test_accepted_answers_of_lessons_and_placement():
    assert accused([text for _, text in answers(2)]) == []


def test_right_examples_of_rule_cards():
    assert accused(card_examples()[0]) == []


@pytest.mark.parametrize("note", ["06", "07"])
def test_examples_printed_in_the_notes(note):
    assert accused(printed(note)[::3]) == []


def test_right_side_and_matters_of_taste():
    assert accused([right for _, _, right in pairs()]) == []
    assert accused([wrong for kind, wrong, _ in pairs() if kind != "error"]) == []


@pytest.mark.parametrize("prose", [True, False])
def test_real_sentences(prose):
    """Sixty lines of the development sample. When the checker was built all 1,000 were run, and each error was read by hand."""
    lines = [x.text if any("ऀ" <= c <= "ॿ" for c in x.text) else deva(x.text) for x in corpus.gold_sample(60, prose=prose, part="dev")]
    assert accused(lines) == []


@pytest.mark.parametrize("text", [
    # accused once, on lines of the corpus that are no longer held out
    "वैवस्वतो व्यापृतः सत्रहेतोस् तेन त्विमे न म्रियन्ते मनुष्याः", "जितवान्कृष्णपक्षीयैर्गोपैरन्ये पराजिताः",
    "व्यक्तं किष्कुशतोत्सेधो विहितो विश्वकर्मणा", "तथा पुरुषः कारणमन्यत्र इह शास्त्रे पशुत्वात् कार्यत्वेन व्याख्यातः",
    "पच्यमानचयनेष्टकादहनदग्धानीव नादृश्यन्त दुरितानि", "मदनदहनम् इव वहति सदाहम्", "स्तुतिर् एव कार्यम्",
    # regular by rule: 1.3.92 allows both voices; a passive that looks like the active; a verb of another class
    "मनुष्याः म्रियन्ते", "अहं वर्त्स्यामि", "अहं कल्प्स्यामि", "बालकेन अधीयते", "त्वम् तृप्यसि", "त्वम् आसीदसि", "बालकः पठिता",
    "एते जाती स्तः", "सः देवता अस्ति",
    # a locative absolute, a length of time, an adverb
    "तद् एकस्मिन् प्रसारिते अर्धपीडितकम्", "सोमः पञ्चशतं राजा तथैव वरुणः शतम्", "समन्तपञ्चकाद् बाह्यं शिबिराणि सहस्रशः",
    # verses: a word may belong to the next clause, and a poet may write "so" before a consonant
    "त्रैगुण्यविषया वेदा निस्त्रैगुण्यो भवार्जुन", "तत्र मुक्तादरस्नेहो विलुप्तं यत्र सौहृदम्", "तद् गृहाण महाराज पूजार्हो नौ मतो भवान्",
    "कच्चित् सकामा सुखिता कैकेयी सा भविष्यति", "मातरिश्वा ददौ पुत्रं भीमं नाम महाबलम्", "सृष्ट्वासुरांस्ततः सो वै तनुमन्यामगृह्णत",
    "गोचरे यस्य मुष्येत तेन चौराः प्रयत्नतः", "सत्यं शौचम् अनायासो मङ्गलं प्रियवादिता",
    # lists, headings and rules without a verb
    "विज्ञाता विज्ञानं विज्ञेयम् इति", "एत एव द्वे संघाटी", "वा ह च छन्दसि", "वो विधूनने जुक्",
    # mahattama is no compound; an object of the verb's own kind
    "तन् नो भवान् वै भगवत्प्रधानो महत्तमैकान्तपरायणस्य", "कच्चित् पुत्रा जीवपुत्राः सुसम्यग् वर्तन्ते वो वृत्तिम् अनृशंसरूपाम्",
])
def test_once_accused(text):
    assert accused([text]) == []


@pytest.mark.parametrize("text", [
    "सः वनं गतः", "सा गृहं गता", "सः ग्रामं प्राप्तः", "सः मधुरं गायति", "सः सुखं जीवति", "सा दीप इव प्रकाशते", "सा दीपः इव शोभना",
    "तस्याः मुखं चन्द्रः इव सुन्दरम् अस्ति", "सीता रामः च वनं गच्छतः", "सः बालिकायै पुष्पं ददाति", "वृद्धः ग्रामं गतः", "सः मम मित्रम् अस्ति",
    "अयं जनः नगरं गतः", "सः वृक्षम् आरूढः", "ते वनं गताः", "अहं गृहं गतः", "तेन फलं खादितम्", "रामेण रावणः हतः", "का गता", "अहं प्रसन्ना अस्मि",
])
def test_plain_sentences_draw_no_remark(text):
    """Written for the test, with the patterns of notes 06 and 07: a beginner should not be made to doubt these."""
    assert [d.code for d in check(text).diagnostics if d.level in ("error", "check", "unknown")] == []

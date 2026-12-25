"""Advice about style: few, and only what the notes support. "Writing powerful Sanskrit" 01 and 03, and the checklist.

The notes give no numbers for sentence length; the limits here are set wide, so that only an extreme is mentioned.
"""

from __future__ import annotations

from collections.abc import Iterator
from itertools import groupby

from .. import sandhi
from ..contracts import Edit
from ..text import render
from .finding import Finding
from .say import bi, explained, with_words
from .words import S

_LONG_SENTENCE = 25
_LONG_COMPOUND = 4                                           # members; the rule card says two, or three with a known pair
_IN_A_ROW = 3
_MOST = 3                                                    # pieces of advice for one paragraph
_WEAK = frozenset({"kf", "BU", "as"})


def check(sentences: list[S], style: str, level: int | None) -> list[tuple[S, Finding]]:
    """The most useful advice for a paragraph, best first."""
    found = [*_long_sentences(sentences), *_long_compounds(sentences), *_weak_verbs(sentences), *_passives(sentences), *_same_opening(sentences)]
    if style == "traditional" or style == "lasting" and level is not None and level > 2:
        found += _unjoined(sentences, style)
    found.sort(key=lambda f: -f[1].weight)
    return found[: 1 if level is not None and level < 2 else _MOST]


def _long_sentences(sentences: list[S]) -> Iterator[tuple[S, Finding]]:
    for s in sentences:
        if len(s.words) > _LONG_SENTENCE:
            yield s, Finding(
                "style.long-sentence", "suggestion", 0, bi("यह वाक्य बहुत लम्बा है", "This sentence is very long"),
                [bi("इसे ज़ोर से पढ़िए। साँस कहाँ टूटती है?", "Read it aloud. Where do you run out of breath?")],
                bi(f"इसमें {len(s.words)} शब्द हैं। जहाँ एक बात पूरी हो, वहाँ वाक्य तोड़ दीजिए। एक छोटा वाक्य लम्बे के बाद ज़्यादा असर करता है।", f"It has {len(s.words)} words. Where one thought is complete, end the sentence. A short one after a long one strikes harder."),
                (), confidence=0.5, weight=28)


def _long_compounds(sentences: list[S]) -> Iterator[tuple[S, Finding]]:
    for s in sentences:
        for w in s.words:
            if w.top is not None and w.top.members >= _LONG_COMPOUND:
                yield s, Finding(
                    "style.long-compound", "suggestion", w.i, bi("यह समास लम्बा है", "This compound is long"),
                    [bi("इसे तोड़कर देखिए: सबसे ज़रूरी बात इसके भीतर छिप तो नहीं गई?", "Open it up. Is the most important thing hidden inside?")],
                    explained(with_words("{w} में बहुत शब्द जुड़े हैं।", "{w} joins many words.", w=w.text), "compound.length"), ("compound.length",), confidence=0.5, weight=26)


def _runs(sentences: list[S], what) -> Iterator[tuple[S, int, str]]:
    """Sentences in a row for which `what` gives the same answer: the third one, how many, the answer."""
    for answer, group in groupby(sentences, key=what):
        run = list(group)
        if answer and len(run) >= _IN_A_ROW:
            yield run[_IN_A_ROW - 1], len(run), answer


def _weak_verbs(sentences: list[S]) -> Iterator[tuple[S, Finding]]:
    def weak(s: S) -> str:
        verbs = [w for w in s.words if w.is_finite]
        return verbs[0].lemma if len(verbs) == 1 and verbs[0].lemma in _WEAK else ""

    for s, many, _ in _runs(sentences, weak):
        verb = next(w for w in s.words if w.is_finite)
        yield s, Finding(
            "style.weak-verb", "suggestion", verb.i, bi("एक ही सामान्य क्रिया बार-बार", "The same general verb again and again"),
            [with_words("{v} यहाँ सच में क्या बता रहा है?", "What does {v} really tell us here?", v=verb.text)],
            with_words(f"लगातार {many} वाक्यों की क्रिया यही है। जहाँ हो सके, ठीक वही क्रिया लिखिए जो काम हो रहा है।", f"{many} sentences in a row have this verb. Where you can, use the verb that names the very action.", v=verb.text), ("hindi.karna",) if verb.lemma == "kf" else (),
            confidence=0.5, weight=24)


def _passives(sentences: list[S]) -> Iterator[tuple[S, Finding]]:
    def passive(s: S) -> str:
        return "yes" if any(w.is_finite and w.top.voice == "passive" for w in s.words) else ""

    for s, many, _ in _runs(sentences, passive):
        verb = next(w for w in s.words if w.is_finite and w.top.voice == "passive")
        yield s, Finding(
            "style.passives", "suggestion", verb.i, bi("लगातार कई वाक्य “… से किया जाता है” वाले", "Several passive sentences in a row"),
            [bi("काम करने वाला कौन है? क्या उसे वाक्य का कर्ता बना सकते हैं?", "Who does it? Could that person be the subject?")],
            bi(f"{many} वाक्य एक के बाद एक ऐसे हैं। इनमें से एक-दो सीधे कहिए, ताकि करने वाला दिखे।", f"{many} sentences in a row are passive. Say one or two directly, so that the doer is seen."), ("voice.passive",), confidence=0.5, weight=22)


def _same_opening(sentences: list[S]) -> Iterator[tuple[S, Finding]]:
    def pronoun(s: S) -> str:
        return s.words[0].text if s.words[0].personal and s.words[0].only(1) and any(w.is_finite for w in s.words) else ""

    for s, many, word in _runs(sentences, pronoun):
        yield s, Finding(
            "style.repeated-pronoun", "suggestion", 0, with_words("हर वाक्य {w} से शुरू हो रहा है", "Every sentence begins with {w}", w=word),
            [with_words("{w} हटाकर पढ़िए। क्या अर्थ बदलता है?", "Read it without {w}. Does the meaning change?", w=word)],
            bi(f"{many} वाक्य एक ही शब्द से शुरू हैं। संस्कृत की क्रिया अपने आप बता देती है कि “मैं” है या “तुम”, इसलिए उसे छोड़ सकते हैं।", f"{many} sentences open with the same word. A Sanskrit verb already says “I” or “you”, so you can leave it out."), ("agree.verb-subject",), confidence=0.5, weight=23)


def _unjoined(sentences: list[S], style: str) -> Iterator[tuple[S, Finding]]:
    """The first sentence whose words the chosen style would join."""
    for s in sentences:
        if any(w.kind != "word" or w.breaks for w in s.words[:-1]) or len(s.words) < 2:
            continue
        joined = render(sandhi.link([w.text for w in s.words], style=style).text, s.script)
        start, end = s.words[0].start, s.words[-1].end
        if joined == s.text[start:end]:
            continue
        yield s, Finding(
            "sandhi.style", "suggestion", 0, bi("चाहें तो शब्द जोड़ सकते हैं", "You may join the words"),
            [bi("शब्दों के अंत और अगले शब्द की शुरुआत को साथ बोलकर देखिए।", "Say the end of each word together with the start of the next.")], explained(bi("अलग लिखे शब्द पूरी तरह ठीक हैं।", "The words are quite right as they stand."), "sandhi.when"), ("sandhi.when",),
            edits=[(bi("शब्द जोड़कर लिखिए", "Write the words joined"), [Edit(start=start, end=end, text=joined)])], confidence=0.4, weight=5)
        return

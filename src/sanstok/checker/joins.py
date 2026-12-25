"""Words joined wrongly. Words left apart are always right; a join that is made must be made by the rules. Notes 02."""

from __future__ import annotations

from collections.abc import Iterator

from .. import sandhi
from ..text import sounds, to_slp1
from .finding import Change, Finding, Repair, one
from .say import bi, explained, with_words
from .words import S, W, readings

_VOICELESS = frozenset(sounds.VOICELESS)
_FINAL_R = {"punaH", "prAtaH", "antaH"}
_LITTLE = frozenset({"ca", "api", "eva", "iti", "tu", "hi", "vA", "asti", "atra", "tatra"})


def check(s: S) -> Iterator[Finding]:
    for n, w in enumerate(s.words):
        after = s.words[n + 1] if n + 1 < len(s.words) else None
        if after is not None:
            yield from _so(w)
            if not w.breaks:
                yield from _o_before(s, w, after)
                yield from _r_before(s, w, after)
                yield from _dual(s, w, after)
        yield from _run_together(w)


def _write(form: str, w: W) -> Repair:
    return Repair(with_words("{f} लिखिए", "Write {f}", f=form), (one(w, form),))


def _so(w: W) -> Iterator[Finding]:
    """so gacCati."""
    if w.text not in ("so", "ezo") or w.known:
        return
    right = w.text[:-1] + "aH"
    yield Finding(
        "sandhi.sah", "error", w.i, with_words("{w} यहाँ नहीं बनता", "{w} does not occur here", w=w.text),
        [with_words("{a} के बाद वाला अक्षर देखिए।", "Look at the sound after {a}.", a=w.text),
         with_words("{r} बाकी शब्दों जैसा नहीं चलता: व्यंजन से पहले उसका विसर्ग बस हट जाता है।", "{r} is unlike other words: before a consonant its visarga simply drops.", r=right)],
        explained(with_words("{r} केवल “अ” से पहले {w} बनता है।", "{r} becomes {w} only before a.", r=right, w=w.text), "6.1.132"), ("6.1.132",),
        [_write(right[:-1], w), Repair(with_words("या अलग रखिए: {f}", "Or keep it apart: {f}", f=right), (one(w, right),))], confidence=0.95, weight=94)


def _typed(s: S, w: W) -> str:
    return to_slp1(w.surface, s.script)


def _o_before(s: S, w: W, after: W) -> Iterator[Finding]:
    """rAmo paWati: aH becomes o only before a and voiced consonants."""
    if not w.text.endswith("aH") or not _typed(s, w).endswith("o") or not after.text:
        return
    first = after.text[0]
    if w.text in _FINAL_R:
        joined = sandhi.join(w.text, after.text)[0].text
        yield Finding(
            "sandhi.final-r", "error", w.i, with_words("{w} का विसर्ग असल में “र्” है", "The visarga of {w} is really an r", w=w.text),
            [with_words("{w} बाकी विसर्ग वाले शब्दों जैसा नहीं है।", "{w} is not like other words in visarga.", w=w.text)],
            explained(bi("", ""), "sandhi.final-r"), ("sandhi.final-r",),
            [Repair(with_words("{f} लिखिए", "Write {f}", f=joined), (Change(w.i, after.i, tuple(joined.split(" "))),)), _apart(w.i, after.i, w.text, after.text)],
            related=(after.i,), confidence=0.95, weight=94)
    elif (first in _VOICELESS or first in sounds.VOWELS and first != "a") and not _elided(s, w, after):
        yield Finding(
            "sandhi.visarga-o", "error", w.i, bi("यहाँ विसर्ग “ओ” नहीं बनता", "The visarga does not become o here"),
            [with_words("अगले शब्द {b} का पहला अक्षर देखिए।", "Look at the first sound of the next word, {b}.", b=after.text),
             bi("“ओ” केवल “अ” और घोष व्यंजनों (ग, ज, द, ब, म …) से पहले बनता है।", "o appears only before a and before voiced consonants (g, j, d, b, m …).")],
            explained(with_words("{b} ऐसे अक्षर से शुरू नहीं होता, इसलिए {a} ही रहेगा।", "{b} does not begin with such a sound, so {a} stays.", a=w.text, b=after.text), "6.1.114"), ("6.1.114",),
            [_write(w.text, w)], related=(after.i,), confidence=0.95, weight=94)


def _elided(s: S, w: W, after: W) -> bool:
    """taruRo 'SvaH: the next word has lost its a."""
    return any(mark in s.typed()[w.start - s.start:after.start - s.start + 1] for mark in "ऽ'’‘")


def _apart(first: int, last: int, a: str, b: str) -> Repair:
    return Repair(with_words("या अलग रखिए: {a} {b}", "Or keep them apart: {a} {b}", a=a, b=b), (Change(first, last, (a, b)),))


_OWN_R = frozenset({"antaH", "prAtaH", "punaH", "svaH"})


def _r_before(s: S, w: W, after: W) -> Iterator[Finding]:
    """kavir paWati."""
    if w.text.endswith("H") and _typed(s, w).endswith("r") and after.text[:1] in _VOICELESS and w.end < after.start:
        cited = w.text in _OWN_R and any(x is not w and x.text in _OWN_R and _typed(s, x).endswith("r") for x in s.words)      # svar antar prAtar: a list
        yield Finding(
            "sandhi.visarga-r", "check" if cited else "error", w.i, bi("यहाँ विसर्ग “र्” नहीं बनता", "The visarga does not become r here"),
            [with_words("अगले शब्द {b} का पहला अक्षर देखिए।", "Look at the first sound of the next word, {b}.", b=after.text)],
            explained(with_words("{b} अघोष अक्षर से शुरू होता है, इसलिए {a} ही रहेगा।", "{b} begins with a voiceless sound, so {a} stays.", a=w.text, b=after.text), "8.3.15"), ("8.3.15",),
            [_write(w.text, w)], related=(after.i,), confidence=0.93, weight=94)


def _dual(s: S, w: W, after: W) -> Iterator[Finding]:
    """kavyatra for kavI atra: a dual in I, U, e never joins."""
    if w.text[-1:] not in ("I", "U", "e") or w.end < after.start or after.text[:1] not in sounds.VOWELS or w.pronoun:
        return
    if not w.is_nominal or not w.all(lambda r: r.nominal and r.number == 2) or _typed(s, w) == w.text:
        return
    yield Finding(
        "sandhi.dual", "check", w.i, bi("द्विवचन का -ई, -ऊ, -ए सन्धि में नहीं मिलता", "A dual in -ī, -ū, -e never merges"),
        [with_words("{a}: एक, दो या बहुत?", "{a}: one, two or many?", a=w.text), bi("“दो” वाला रूप अगले शब्द से नहीं जुड़ता।", "The form for two does not melt into the next word.")],
        explained(with_words("{a} द्विवचन है, इसलिए {b} से अलग रहता है।", "{a} is dual, so it stays apart from {b}.", a=w.text, b=after.text), "sandhi.pragrhya"), ("sandhi.pragrhya", "1.1.11"),
        [_apart(w.i, after.i, w.text, after.text)], related=(after.i,), confidence=0.93, weight=94)


def _run_together(w: W) -> Iterator[Finding]:
    """gurUnca, tatca, puno'pi: two words set side by side without the change the join asks for."""
    if w.known or w.kind != "word" or len(w.text) < 4:
        return
    if "'" in w.text:
        a, _, b = w.text.partition("'")
        first = a[:-1] + "aH" if a.endswith("o") else a
        if first in _FINAL_R:
            yield _repaired(w, first, "a" + b, "sandhi.final-r", "sandhi.final-r")
        return
    for i in range(2, len(w.text) - 1):
        a, b = w.text[:i], w.text[i:]
        if a[-1] not in "ntmdk" or b not in _LITTLE or b == "vA" and a[-1] == "t" or not (_common(a) and _common(b)):
            continue
        if sandhi.join(a, b)[0].text.replace(" ", "") == w.text:
            continue
        card = "8.3.7" if a[-1] == "n" and b[0] in "cCwWtT" else "8.4.40" if a[-1] in "tn" and b[0] in "cCjJS" else "sandhi.when"
        yield _repaired(w, a, b, "sandhi.run-together", card)
        return


def _common(word: str) -> bool:
    return any(r.source == "forms" and r.score > 0.2 and not r.members for r in readings(word))


def _repaired(w: W, a: str, b: str, code: str, card: str) -> Finding:
    joined = sandhi.join(a, b)[0].text
    return Finding(
        code, "error", w.i, bi("दो शब्द बिना नियम के जोड़ दिए गए हैं", "Two words are joined against the rules"),
        [with_words("{w} में दो शब्द हैं: {a} और {b}।", "{w} holds two words: {a} and {b}.", w=w.text, a=a, b=b),
         bi("जोड़ने पर बीच का अक्षर बदलता है। या उन्हें अलग रहने दीजिए।", "When they are joined, the sound between them changes. Or leave them apart.")],
        explained(with_words("{a} और {b} जुड़कर {j} बनते हैं।", "{a} and {b} join into {j}.", a=a, b=b, j=joined), card), (card,),
        [Repair(with_words("{f} लिखिए", "Write {f}", f=joined), (Change(w.i, w.i, tuple(joined.split(" "))),)), _apart(w.i, w.i, a, b)], confidence=0.93, weight=96)

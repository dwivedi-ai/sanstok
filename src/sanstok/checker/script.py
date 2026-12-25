"""Slips of the keyboard: a colon for the visarga, look-alike characters, the dot at the end of a sentence. Notes 01."""

from __future__ import annotations

from collections.abc import Iterator

from ..contracts import Edit
from ..text import clean, sounds
from .finding import Finding
from .say import bi, explained
from .words import S

_COLONS = ":\ua789\u02d0\uff1a\u2236"
_BARS = "|\u00a6\u2502\u01c0\u05c0\uff5c"


def check(s: S) -> Iterator[Finding]:
    typed = s.typed()
    slips = [(s.start + a, s.start + b, new) for a, b, new in clean(typed)[1]]
    colons = [e for e in slips if s.text[e[0] : e[1]] in _COLONS]
    others = [e for e in slips if e not in colons and new_matters(s.text[e[0] : e[1]], e[2])]
    if colons:
        yield _slip(
            s, colons, "script.colon", "check", bi("विसर्ग की जगह कोलन लिखा है", "A colon stands where the visarga belongs"),
            bi("शब्द के अंत के दो बिन्दु देखिए।", "Look at the two dots at the end of the word."), bi("कोलन (:) और विसर्ग (ः) एक जैसे दिखते हैं, पर अलग अक्षर हैं।", "The colon (:) and the visarga (ः) look alike but are different characters."),
            "script.visarga", bi("कोलन को विसर्ग कर दीजिए", "Turn the colon into a visarga"))
    if others:
        yield _slip(
            s, others, "script.look-alike", "suggestion", bi("एक अक्षर दूसरे ढंग से लिखा गया है", "A character is typed in an unusual way"),
            bi("यह अक्षर दिखने में ठीक है, पर कंप्यूटर इसे दूसरा अक्षर मानता है।", "It looks right, but to a computer it is another character."),
            bi("ठीक अक्षर लिखेंगे तो खोज और शब्दकोश में भी शब्द मिलेगा।", "With the right character, search and dictionary will find the word."), "script.letters", bi("ठीक अक्षर लिखिए", "Use the right character"))
    yield from _last_dot(s)


def new_matters(old: str, new: str) -> bool:
    """Bars for dandas are the habit of every keyboard, and nobody sees invisible characters."""
    return bool(new.strip()) and old not in _BARS and bool(old.strip()) and new not in ("।", "॥")


def _slip(s: S, slips, code, level, title, hint, say, rule, label) -> Finding:
    first = slips[0]
    at = next((w.i for w in s.words if w.start <= first[0] <= w.end), 0)
    return Finding(code, level, at, title, [hint], explained(say, rule), (rule,), span=(first[0], first[1]),
                   edits=[(label, [Edit(start=a, end=b, text=new) for a, b, new in slips])], confidence=0.95, weight=40)


def _last_dot(s: S) -> Iterator[Finding]:
    """phalaM at the end of a sentence or before a vowel: m is the better writing."""
    if s.script != "devanagari":
        return
    dots = []
    for n, w in enumerate(s.words):
        after = s.words[n + 1] if n + 1 < len(s.words) else None
        ends = after is None and (s.closed or n > 0)
        if s.text[w.end - 1 : w.end] == "ं" and (ends or after is not None and not w.breaks and after.text[:1] in sounds.VOWELS and after.start > w.end):
            dots.append(w)
    if dots:
        w = dots[0]
        yield Finding(
            "script.anusvara", "suggestion", w.i, bi("यहाँ बिन्दु की जगह म् लिखिए", "Write m here, not the dot"),
            [bi("इस शब्द के बाद क्या है: व्यंजन, स्वर या वाक्य का अंत?", "What follows this word: a consonant, a vowel, or the end?")], explained(bi("", ""), "script.anusvara"), ("script.anusvara",),
            span=(w.end - 1, w.end), edits=[(bi("बिन्दु की जगह म् लिखिए", "Write m for the dot"), [Edit(start=x.end - 1, end=x.end, text="म्") for x in dots])], confidence=0.8, weight=12)

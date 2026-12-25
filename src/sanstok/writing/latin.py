"""A copy in Latin letters (IAST), and counts. Punctuation, line breaks and Latin text stay as they are."""

from __future__ import annotations

import re

_WORD = re.compile("[\u0900-\u094f\u0951-\u0963\u0971-\u097f\u200c\u200d]+")
_SIGNS = {ord(k): v for k, v in {**dict(zip("०१२३४५६७८९", "0123456789", strict=True)),
                                 "।": "|", "॥": "||", "॰": "°", "ॐ": "oṃ"}.items()}
_SYLLABLE = re.compile(
    "[\u0904-\u0914\u0950\u0960\u0961\u0972-\u0977]"                             # a vowel letter
    "|[\u0915-\u0939\u0958-\u095f\u0978-\u097f]\u093c?(?![\u093c\u094d])")          # a consonant that is not dead
_LATIN_VOWELS = re.compile("ai|au|[aāiīuūṛṝḷḹeo]")


def has_devanagari(text: str) -> bool:
    return bool(re.search("[\u0904-\u0939\u0958-\u0961\u0972-\u097f]", text))


def to_latin(text: str) -> str:
    from ..text import iast, to_slp1

    return _WORD.sub(lambda m: iast(to_slp1(m.group(), "devanagari")), text).translate(_SIGNS)


def count_words(text: str) -> int:
    """Pieces between spaces that hold at least one letter. Words joined by sandhi count as one."""
    return sum(any(c.isalpha() for c in part) for part in text.split())


def count_syllables(text: str) -> int:
    if has_devanagari(text):
        return len(_SYLLABLE.findall(text))
    return len(_LATIN_VOWELS.findall(text.lower()))

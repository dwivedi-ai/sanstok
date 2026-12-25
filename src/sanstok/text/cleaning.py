"""Repairs of slips in typing: characters that look right but are not, and stray invisible ones.

Only what cannot change the meaning is repaired: a wrong word stays wrong, for the checker to explain.
Tables: notes 01 section 2 (Unicode Core Specification tables 12-1 to 12-3, DoNotEmit.txt; indic_normalize.py).
"""

from __future__ import annotations

import re
import unicodedata

from .latin import detect, readings
from .scripts import Aligned, read

Edit = tuple[int, int, str]

_SIGN = "\u093e-\u094c\u0962\u0963"
_VOWEL_MARK = "\u0901\u0902\u0903"
_LETTER = "\u0904-\u0939\u0958-\u0961\u0972"
_SOUNDED = f"[{_LETTER}{_SIGN}\u093c]"                       # an akshara that has a vowel ends in one of these
_INVISIBLE = "\u200b\u200c\u200d\u2060\ufeff\u00ad\u200e\u200f"
_COLONS = ":\ua789\u02d0\uff1a\u2236"
_BARS = "|\u00a6\u2502\u01c0\u05c0\uff5c"
_QUOTES = "'\u2019\u2018\u02bc\u02b9`\u00b4"

# Wrong sequences that look right, and what they stand for.
_LOOK_ALIKE = {
    "\u0905\u093e": "\u0906", "\u0930\u094d\u0907": "\u0908", "\u0909\u0941": "\u090a", "\u090f\u0947": "\u0910",
    "\u0905\u094b": "\u0913", "\u0906\u0947": "\u0913", "\u0905\u094c": "\u0914", "\u0906\u0948": "\u0914",
    "\u0905\u0947": "\u090f", "\u0905\u0948": "\u0910", "\u093e\u0947": "\u094b", "\u093e\u0948": "\u094c",
    "\u0945\u0902": "\u0901", "\u0930\u094d\u090b": "\u0930\u0943", "\u0964\u0964": "\u0965",
}
# Letters of Hindi and other languages for the Sanskrit letter meant: क्रीड़ा is क्रीडा.
_NOT_SANSKRIT = dict(zip("\u0958\u0959\u095a\u095b\u095c\u095d\u095e\u095f\u0929\u0931\u0934", "कखगजडढफयनरल")) | {
    "\u090e": "\u090f", "\u0912": "\u0913", "\u0946": "\u0947", "\u094a": "\u094b",
}

_DEVANAGARI_REPAIRS: list[tuple[re.Pattern[str], object]] = [
    (re.compile(f"[{_INVISIBLE}]+"), ""),
    (re.compile("|".join(sorted(_LOOK_ALIKE, key=len, reverse=True))), lambda m: _LOOK_ALIKE[m[0]]),
    (re.compile(f"\u094d[{_INVISIBLE}]*\u093e"), ""),                                    # half letter + the bar of a full one
    (re.compile(f"\u094d(?=[{_SIGN}])"), ""),
    (re.compile(f"([{_VOWEL_MARK}])([{_SIGN}])"), lambda m: m[2] + m[1]),                # anusvara typed before the vowel sign
    (re.compile(f"([{_SIGN}{_VOWEL_MARK}\u094d])\\1+"), lambda m: m[1]),
    (re.compile(f"[{''.join(_NOT_SANSKRIT)}]"), lambda m: _NOT_SANSKRIT[m[0]]),
    (re.compile("(?<=[\u0915-\u0939])\u093c"), ""),
    (re.compile(f"(?<={_SOUNDED})[{_COLONS}](?=[\\s\u0915-\u0939\u0964\u0965,;!?)|]|$)"), "\u0903"),
    (re.compile(f"[{_BARS}]\\s?[{_BARS}]"), "\u0965"),
    (re.compile(f"[{_BARS}]"), "\u0964"),
    (re.compile(f"(?<=[\u0900-\u0963]\\s)[Il](?=\\s|$)"), "\u0964"),
    (re.compile(f"(?<=[\u0947\u094b\u093e\u090f\u0913])[{_QUOTES}S](?=[{_LETTER}])"), "\u093d"),
    (re.compile("[\u00a0\u2000-\u200a\u202f\u3000]"), " "),
]

_ROMAN_LOOK_ALIKE = dict(zip("âîûãĩũşșţțņŗļḩ", "āīūāīūṣṣṭṭṇṛḷḥ")) | dict(zip("аеорсухіѕјһ", "aeopcyxisjh"))
_ROMAN_REPAIRS: list[tuple[re.Pattern[str], object]] = [
    (re.compile(f"[{_INVISIBLE}]+"), ""),
    (re.compile("[a-zA-Z][\u0300-\u036f]+"), lambda m: unicodedata.normalize("NFC", m[0])),
    (re.compile(f"[{''.join(_ROMAN_LOOK_ALIKE)}]"), lambda m: _ROMAN_LOOK_ALIKE[m[0]]),
    (re.compile(f"(?<=[aiueoāīūṛ])[{_COLONS}](?=[\\s,;!?)|]|$)"), "ḥ"),
    (re.compile("(?<=[eo])[\u2018\u02bc\u02b9`\u00b4](?=[a-zāīūṃ])"), "'"),
    (re.compile("[\u00a0\u2000-\u200a\u202f\u3000]"), " "),
]


def clean(text: str) -> tuple[str, list[Edit]]:
    """Repair typing slips. Returns the repaired text and the edits as (start, end, new text) in `text`.

    The edits are in order and do not overlap. Repaired: a colon typed for visarga (not after a space,
    a bare consonant or a digit, nor before `-`), bars and `।।` for dandas, a Latin S or quote mark for the
    avagraha, vowel letters built from two signs, marks in the wrong order or doubled, Hindi dotted
    letters, invisible joiners and odd spaces. In roman text: cedillas and circumflexes, Cyrillic
    letters and separate accents. Text in an ASCII scheme is left alone apart from invisible characters.
    """
    script = detect(text)
    if script == "devanagari":
        repairs = _DEVANAGARI_REPAIRS
    elif script == "iast":
        repairs = _ROMAN_REPAIRS
    else:
        repairs = _ROMAN_REPAIRS[:1] + _ROMAN_REPAIRS[-1:]
    current, origin = text, [(i, i + 1) for i in range(len(text))]
    touched = [False] * len(text)
    gaps: dict[int, tuple[int, int]] = {}                    # deletions, by where they stood in the original
    for pattern, replacement in repairs:
        if not pattern.search(current):
            continue
        out: list[str] = []
        places: list[tuple[int, int]] = []
        marks: list[bool] = []
        last = 0
        for match in pattern.finditer(current):
            new = replacement(match) if callable(replacement) else replacement
            if new == match[0]:
                continue
            start, end = match.span()
            out.append(current[last:start] + new)
            places += origin[last:start]
            marks += touched[last:start]
            span = (origin[start][0], origin[end - 1][1])
            if new:
                places += [span] * len(new)
                marks += [True] * len(new)
            else:
                gaps[span[0]] = span
            last = end
        current = "".join(out) + current[last:]
        origin = places + origin[last:]
        touched = marks + touched[last:]
    return current, _edits(text, current, origin, touched, gaps)


def _edits(text: str, current: str, origin: list[tuple[int, int]], touched: list[bool], gaps: dict[int, tuple[int, int]]) -> list[Edit]:
    """Merge the changed characters into edits of the original."""
    pieces: list[list] = []
    for k, changed in enumerate(touched):
        if changed:
            start, end = origin[k]
            if pieces and start < pieces[-1][1]:
                pieces[-1][1] = max(end, pieces[-1][1])
                pieces[-1][2] += current[k]
            else:
                pieces.append([start, end, current[k]])
    pieces += [[start, end, ""] for start, end in gaps.values()]
    pieces.sort()
    merged: list[list] = []
    for start, end, new in pieces:
        if merged and start < merged[-1][1]:
            merged[-1][1] = max(end, merged[-1][1])
            merged[-1][2] += new
        else:
            merged.append([start, end, new])
    return [(start, end, new) for start, end, new in merged if text[start:end] != new]


def origins(text: str, edits: list[Edit]) -> list[tuple[int, int]]:
    """For each character of the cleaned text, the stretch of the original it came from."""
    out: list[tuple[int, int]] = []
    last = 0
    for start, end, new in edits:
        out += [(i, i + 1) for i in range(last, start)]
        out += [(start, end)] * len(new)
        last = end
    return out + [(i, i + 1) for i in range(last, len(text))]


def align(text: str, script: str | None = None) -> Aligned:
    """Clean and convert to SLP1, keeping for every sound its place in the original text.

    A word typed without diacritics is given its likeliest reading, and each sound points to the whole word.
    """
    repaired, edits = clean(text)
    script = script or detect(repaired)
    slp1, spans = _read_plain(repaired) if script == "plain" else read(repaired, script)
    if edits:
        origin = origins(text, edits)
        spans = [(origin[a][0], origin[b - 1][1]) for a, b in spans]
    return Aligned(slp1, tuple(spans))


def _read_plain(text: str) -> tuple[str, list[tuple[int, int]]]:
    out: list[str] = []
    spans: list[tuple[int, int]] = []
    for match in re.finditer(r"[^\W\d_][^\W\d_'’]*|.", text, re.DOTALL):
        if match[0][0].isalpha():
            sounds = next(iter(readings(match[0], 1)), "?")
        else:
            sounds = read(match[0], "slp1")[0]
        out.append(sounds)
        spans += [match.span()] * len(sounds)
    return "".join(out), spans

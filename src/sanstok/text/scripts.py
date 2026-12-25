"""Writing systems in and out of SLP1, with the place of every sound in the original text.

Letter tables: notes 01 sections 1 and 7 (Unicode chart; Scharf & Hyman, Appendix B; common_maps).
In SLP1 `.` is a danda and `..` a double danda. A letter with no Sanskrit sound (an English f in a
Devanagari line) becomes `?`, never a sound that was not written.
"""

from __future__ import annotations

import unicodedata
from functools import lru_cache
from typing import NamedTuple

from .sounds import CONSONANTS, VOWELS

VIRAMA = "\u094d"
_JOINERS = "\u200b\u200c\u200d\u2060\ufeff\u00ad\u200e\u200f"

_INDEPENDENT = dict(zip("अआइईउऊऋॠऌॡएऐओऔ", "aAiIuUfFxXeEoO"))
_SIGNS = dict(zip("\u093e\u093f\u0940\u0941\u0942\u0943\u0944\u0962\u0963\u0947\u0948\u094b\u094c", "AiIuUfFxXeEoO"))
_CONSONANTS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ", "kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL"))
_MARKS = {"\u0902": "M", "\u0903": "H", "\u0901": "~", "\u093d": "'", "\u0950": "oM"}
_DIGITS = dict(zip("०१२३४५६७८९", "0123456789"))
_DANDAS = {"\u0964": ".", "\u0965": ".."}

# Letters of other languages, read as the nearest Sanskrit sound; `clean` reports them.
_FOREIGN_INDEPENDENT = {"\u090d": "e", "\u090e": "e", "\u0911": "o", "\u0912": "o", "\u0904": "a", "\u0972": "a"}
_FOREIGN_SIGNS = {"\u0945": "e", "\u0946": "e", "\u0949": "o", "\u094a": "o"}
_FOREIGN_CONSONANTS = dict(zip("\u0958\u0959\u095a\u095b\u095c\u095d\u095e\u095f\u0929\u0931\u0934", "kKgjqQPynrl"))
_VISARGA_FORMS = "\u1cf5\u1cf6\u1cf2\u1cf3"                    # before k and p; half visarga

_ALL_INDEPENDENT = _INDEPENDENT | _FOREIGN_INDEPENDENT
_ALL_SIGNS = _SIGNS | _FOREIGN_SIGNS
_ALL_CONSONANTS = _CONSONANTS | _FOREIGN_CONSONANTS
_SILENT = set(_JOINERS) | {"\u093c"}                          # nukta

_STOPS_ROMAN = {"k": "k", "kh": "K", "g": "g", "gh": "G", "p": "p", "ph": "P", "b": "b", "bh": "B", "m": "m",
                "y": "y", "r": "r", "l": "l", "v": "v", "h": "h", "s": "s", "n": "n", "j": "j", "jh": "J",
                "t": "t", "th": "T", "d": "d", "dh": "D"}
_DOTTED_BY_CAPITALS = {"T": "w", "Th": "W", "D": "q", "Dh": "Q", "N": "R"}
_VOWELS_ROMAN = {"a": "a", "i": "i", "u": "u", "e": "e", "ai": "E", "o": "o", "au": "O"}
_LONG_CAPITALS = {"A": "A", "I": "I", "U": "U"}

ROMAN: dict[str, dict[str, str]] = {
    "iast": _STOPS_ROMAN | _VOWELS_ROMAN | {
        "ā": "A", "ī": "I", "ū": "U", "ṛ": "f", "ṝ": "F", "ḷ": "x", "ḹ": "X", "ṃ": "M", "ḥ": "H", "m̐": "~",
        "ṅ": "N", "c": "c", "ch": "C", "ñ": "Y", "ṭ": "w", "ṭh": "W", "ḍ": "q", "ḍh": "Q", "ṇ": "R", "ś": "S", "ṣ": "z",
        "ḻ": "L", "ḻh": "Lh", "'": "'", "’": "'", "aï": "ai", "aü": "au",
        # ISO 15919 and Whitney where they do not clash with IAST
        "r̥": "f", "r̥̄": "F", "l̥": "x", "l̥̄": "X", "ē": "e", "ō": "o", "ṁ": "M", "a:i": "ai", "a:u": "au",
        "ẖ": "H", "ḫ": "H", "ç": "S",
    },
    "hk": _STOPS_ROMAN | _VOWELS_ROMAN | _LONG_CAPITALS | _DOTTED_BY_CAPITALS | {
        "R": "f", "RR": "F", "lR": "x", "lRR": "X", "M": "M", "H": "H", "~": "~", "'": "'",
        "G": "N", "c": "c", "ch": "C", "J": "Y", "z": "S", "S": "z", "L": "L",
    },
    "itrans": _STOPS_ROMAN | _VOWELS_ROMAN | _LONG_CAPITALS | _DOTTED_BY_CAPITALS | {
        "aa": "A", "ii": "I", "ee": "I", "uu": "U", "oo": "U", "RRi": "f", "R^i": "f", "RRI": "F", "R^I": "F",
        "LLi": "x", "L^i": "x", "LLI": "X", "L^I": "X", "M": "M", ".n": "M", ".m": "M", "H": "H", ".N": "~", ".a": "'", "'": "'",
        "~N": "N", "N^": "N", "ch": "c", "Ch": "C", "chh": "C", "~n": "Y", "JN": "Y", "GY": "jY", "sh": "S", "Sh": "z",
        "shh": "z", "x": "kz", "kSh": "kz", "w": "v", "L": "L", "OM": "oM", "_": "",
    },
    "velthuis": _STOPS_ROMAN | _VOWELS_ROMAN | _LONG_CAPITALS | {
        "aa": "A", "ii": "I", "uu": "U", ".r": "f", ".rr": "F", ".l": "x", ".ll": "X", ".m": "M", ".h": "H", "~m": "~",
        ".a": "'", "'": "'", '"n': "N", "c": "c", "ch": "C", "~n": "Y", ".t": "w", ".th": "W", ".d": "q", ".dh": "Q",
        ".n": "R", '"s': "S", ".s": "z", "L": "L",
    },
    "wx": {
        "a": "a", "A": "A", "i": "i", "I": "I", "u": "u", "U": "U", "q": "f", "Q": "F", "L": "x", "LY": "X",
        "e": "e", "E": "E", "o": "o", "O": "O", "M": "M", "H": "H", "z": "~", "Z": "'",
        "k": "k", "K": "K", "g": "g", "G": "G", "f": "N", "c": "c", "C": "C", "j": "j", "J": "J", "F": "Y",
        "t": "w", "T": "W", "d": "q", "D": "Q", "N": "R", "w": "t", "W": "T", "x": "d", "X": "D", "n": "n",
        "p": "p", "P": "P", "b": "b", "B": "B", "m": "m", "y": "y", "r": "r", "l": "l", "v": "v",
        "S": "S", "R": "z", "s": "s", "h": "h", "lY": "L",
    },
    "slp1": {c: c for c in VOWELS + CONSONANTS + "MH~'"} | {"Z": "H", "V": "H"},
}
_PUNCTUATION = {"||": "..", "|": ".", "॥": "..", "।": "."}
_LONGEST = {name: max(map(len, table)) for name, table in ROMAN.items()}


class Aligned(NamedTuple):
    """Text in SLP1 with, for each character, the stretch of the original it came from."""
    slp1: str
    spans: tuple[tuple[int, int], ...]

    def source(self, start: int, end: int) -> tuple[int, int]:
        """Where slp1[start:end] stands in the original. Neighbours share a letter when one akshara holds both."""
        if start >= end:
            edge = self.spans[start][0] if start < len(self.spans) else (self.spans[-1][1] if self.spans else 0)
            return edge, edge
        return min(s for s, _ in self.spans[start:end]), max(e for _, e in self.spans[start:end])


def _other(c: str) -> str:
    """What a character that is no letter of the scheme becomes."""
    if c in _DIGITS:
        return _DIGITS[c]
    if c.isalpha() and c != "\u0971":
        return "?"
    if c.isspace():
        return " " if c not in "\n\t" else c
    return "" if unicodedata.category(c) in ("Mn", "Mc", "Cf") else c


def _read_devanagari(text: str) -> tuple[str, list[tuple[int, int]]]:
    out: list[str] = []
    spans: list[tuple[int, int]] = []

    def put(sounds: str, start: int, end: int) -> None:
        out.extend(sounds)
        spans.extend([(start, end)] * len(sounds))

    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in _ALL_CONSONANTS:
            j = i + 1
            while j < n and text[j] in _SILENT:
                j += 1
            following = text[j] if j < n else ""
            if following == VIRAMA:
                put(_ALL_CONSONANTS[c], i, j + 1)
                i = j + 1
            else:
                put(_ALL_CONSONANTS[c], i, j)
                if following not in _ALL_SIGNS or not following:
                    put("a", i, j)
                i = j
            continue
        if c in _ALL_SIGNS:
            put(_ALL_SIGNS[c], i, i + 1)
        elif c in _ALL_INDEPENDENT:
            put(_ALL_INDEPENDENT[c], i, i + 1)
        elif c in _MARKS:
            put(_MARKS[c], i, i + 1)
        elif c in _DANDAS:
            put(_DANDAS[c], i, i + 1)
        elif c in _VISARGA_FORMS:
            put("H", i, i + 1)
        elif c not in _SILENT and c != VIRAMA:
            put(_other(c), i, i + 1)
        i += 1
    return _nasal_glides("".join(out), spans)


def _nasal_glides(slp1: str, spans: list[tuple[int, int]]) -> tuple[str, list[tuple[int, int]]]:
    """a~ll -> al~l: print sets the candrabindu over the vowel, the sound belongs to the l (8.4.60)."""
    if "~" not in slp1:
        return slp1, spans
    chars = list(slp1)
    for i in range(1, len(chars) - 2):
        if chars[i] == "~" and chars[i - 1] in VOWELS and chars[i + 1] in "lyv" and chars[i + 2] == chars[i + 1]:
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
            spans[i], spans[i + 1] = spans[i + 1], spans[i]
    return "".join(chars), spans


def _composed(text: str, lower: bool) -> tuple[str, list[tuple[int, int]]]:
    """Text with letter + combining marks composed, and the place of each new character."""
    if text.isascii():
        return text.lower() if lower else text, [(i, i + 1) for i in range(len(text))]
    out: list[str] = []
    spans: list[tuple[int, int]] = []
    i = 0
    while i < len(text):
        j = i + 1
        while j < len(text) and unicodedata.combining(text[j]):
            j += 1
        cluster = unicodedata.normalize("NFC", text[i:j])
        for c in cluster.lower() if lower else cluster:
            out.append(c)
            spans.append((i, j))
        i = j
    return "".join(out), spans


def _read_roman(text: str, scheme: str) -> tuple[str, list[tuple[int, int]]]:
    table, longest = ROMAN[scheme], _LONGEST[scheme]
    source, places = _composed(text, lower=scheme == "iast")
    out: list[str] = []
    spans: list[tuple[int, int]] = []
    i, n = 0, len(source)
    while i < n:
        for size in range(min(longest, n - i), 0, -1):
            piece = source[i : i + size]
            if piece in table:
                sounds = table[piece]
                break
            if piece in _PUNCTUATION:
                sounds = _PUNCTUATION[piece]
                break
        else:
            size, sounds = 1, _other(source[i])
        out.extend(sounds)
        spans.extend([(places[i][0], places[i + size - 1][1])] * len(sounds))
        i += size
    return "".join(out), spans


def read(text: str, script: str) -> tuple[str, list[tuple[int, int]]]:
    return _read_devanagari(text) if script == "devanagari" else _read_roman(text, script)


# ------------------------------------------------------------------ out of SLP1

_TO_LETTER = {s: d for d, s in (_INDEPENDENT | _CONSONANTS | _DIGITS).items()} | {"M": "\u0902", "H": "\u0903", "~": "\u0901", "'": "\u093d"}
_TO_SIGN = {s: d for d, s in _SIGNS.items()} | {"a": ""}


@lru_cache(maxsize=65536)
def deva(slp1: str) -> str:
    """SLP1 -> Devanagari. `.` and `..` become dandas; anything that is not a sound is kept."""
    out: list[str] = []
    i, n = 0, len(slp1)
    while i < n:
        c = slp1[i]
        if c in CONSONANTS:
            after = slp1[i + 1 : i + 2]
            if after == "~" and slp1[i + 2 : i + 3] == c:      # vidvA~l likh-: the sign goes over the vowel
                out.append("\u0901" + _TO_LETTER[c] + VIRAMA)
                i += 2
                continue
            out.append(_TO_LETTER[c])
            if after and after in _TO_SIGN:
                out.append(_TO_SIGN[after])
                i += 2
                continue
            out.append(VIRAMA)
        elif c in ".|":
            if slp1[i - 1 : i].isdigit() and slp1[i + 1 : i + 2].isdigit():   # 3.5
                out.append(c)
                i += 1
                continue
            double = slp1[i + 1 : i + 2] == c
            out.append("॥" if double else "।")
            i += double
        else:
            out.append(_TO_LETTER.get(c, c))
        i += 1
    return "".join(out)


def _shortest_first(scheme: str) -> dict[str, str]:
    """SLP1 -> the first spelling listed for it."""
    table: dict[str, str] = {}
    for spelling, sound in ROMAN[scheme].items():
        table.setdefault(sound, spelling)
    return table


_FROM_SLP1 = {name: _shortest_first(name) for name in ROMAN}
_FROM_SLP1["itrans"] |= {"A": "A", "I": "I", "U": "U", "M": "M", "'": ".a"}
_FROM_SLP1["velthuis"] |= {"A": "aa", "I": "ii", "U": "uu", "'": ".a"}
_PLAIN = {"ṛ": "ri", "ṝ": "ri", "ḷ": "li", "ḹ": "li", "ṃ": "m", "ś": "sh", "ṣ": "sh", "c": "ch"}


@lru_cache(maxsize=65536)
def iast(slp1: str) -> str:
    """SLP1 -> IAST. Two vowels that do not form one sound are kept apart: praüga (Scharf & Hyman p. 43)."""
    return _write_roman(slp1, "iast")


def _write_roman(slp1: str, scheme: str) -> str:
    table = _FROM_SLP1[scheme]
    text = "".join(table.get(c, c) for c in slp1)
    if scheme == "iast" and ("ai" in slp1 or "au" in slp1):
        text = "".join(
            {"i": "ï", "u": "ü"}[c] if c in "iu" and slp1[k - 1 : k] == "a" and k else table.get(c, c) for k, c in enumerate(slp1)
        )
    return text


def render(slp1: str, script: str) -> str:
    """SLP1 in the script a person uses, for corrections put into their own text."""
    if script == "devanagari":
        return deva(slp1)
    if script == "iast":
        return iast(slp1)
    if script == "plain":
        letters = "".join(_PLAIN.get(c, c) for c in iast(slp1))
        stripped = unicodedata.normalize("NFD", letters)
        return "".join(c for c in stripped if not unicodedata.combining(c))
    return _write_roman(slp1, script)

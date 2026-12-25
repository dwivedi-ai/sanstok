"""The sounds of Sanskrit in SLP1, and the classes the grammar refers to.

SLP1 writes every sound with exactly one ASCII character, so a sound change is a
character change. Classes follow notes 02 section 1 (Siddhanta-kaumudi on 1.1.9, Whitney ch. II).
"""

from __future__ import annotations

SHORT = "aiufx"                      # hrasva
LONG = "AIUFXeEoO"                   # dirgha; e ai o au always count as long
VOWELS = SHORT + LONG                # ac

ROWS = ("kKgGN", "cCjJY", "wWqQR", "tTdDn", "pPbBm")   # throat, palate, roof, teeth, lips
STOPS = "".join(row[:4] for row in ROWS)
NASALS = "NYRnm"
SEMIVOWELS = "yrlv"
SIBILANTS = "Szs"
CONSONANTS = "".join(ROWS) + SEMIVOWELS + SIBILANTS + "h" + "L"   # L: the Vedic l between vowels

ANUSVARA, VISARGA, CANDRABINDU, AVAGRAHA = "M", "H", "~", "'"
MARKS = ANUSVARA + VISARGA + CANDRABINDU                # lean on the sound before them
LETTERS = VOWELS + CONSONANTS + MARKS + AVAGRAHA

VOICELESS = "kKcCwWtTpPSzs"                             # khar
VOICED_CONSONANTS = "".join(c for c in CONSONANTS if c not in VOICELESS)   # has
FINALS = "kwtpNnmH"                                     # consonants that may end a word before a pause (Macdonell 27)

GUNA = {"a": "a", "A": "A", "i": "e", "I": "e", "u": "o", "U": "o", "f": "ar", "F": "ar", "x": "al", "X": "al"}
VRDDHI = {"a": "A", "A": "A", "i": "E", "I": "E", "e": "E", "E": "E", "u": "O", "U": "O", "o": "O", "O": "O",
          "f": "Ar", "F": "Ar", "x": "Al", "X": "Al"}
LENGTHEN = {"a": "A", "i": "I", "u": "U", "f": "F", "x": "F", "A": "A", "I": "I", "U": "U", "F": "F", "X": "F"}
SHORTEN = {"A": "a", "I": "i", "U": "u", "F": "f", "X": "x"}
GLIDE = {"i": "y", "I": "y", "u": "v", "U": "v", "f": "r", "F": "r", "x": "l", "X": "l"}

_ROW = {c: row for row in ROWS for c in row}


def is_vowel(c: str) -> bool:
    return bool(c) and c in VOWELS


def is_consonant(c: str) -> bool:
    return bool(c) and c in CONSONANTS


def is_letter(c: str) -> bool:
    return bool(c) and c in LETTERS


def voiced(c: str) -> str:
    """A stop as the plain voiced stop of its place: k -> g, bh -> b."""
    return _ROW[c][2] if c in STOPS else c


def voiceless(c: str) -> str:
    """A stop as the plain voiceless stop of its place: g -> k, bh -> p."""
    return _ROW[c][0] if c in STOPS else c


def aspirated(c: str) -> str:
    """A stop with breath added: k -> kh, d -> dh."""
    return {"k": "K", "g": "G", "c": "C", "j": "J", "w": "W", "q": "Q", "t": "T", "d": "D", "p": "P", "b": "B"}.get(c, c)


def nasal_of(c: str) -> str:
    """The nasal of the same place: k -> ng. Other sounds have none and come back unchanged."""
    return _ROW[c][4] if c in _ROW else c


def normalize(slp1: str) -> str:
    """One key for spellings that differ only in how a nasal is written.

    saMgacCati and saNgacCati, saMDi and sanDi are the same words (8.3.23, 8.4.58-59). The class
    nasal is chosen inside a word and m at its end. M stays before y r l v S z s h.
    """
    if "M" not in slp1:
        return slp1
    out = []
    for i, c in enumerate(slp1):
        if c == "M":
            following = slp1[i + 1 : i + 2]
            if following in _ROW:
                c = nasal_of(following)
            elif not following or not is_letter(following):
                c = "m"
        out.append(c)
    return "".join(out)

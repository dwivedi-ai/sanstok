"""What the learner typed, as SLP1: any script, slips of the keyboard repaired, punctuation gone."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from typing import NamedTuple

from .. import text
from ..text.sounds import CONSONANTS, LETTERS, VOWELS

_SCHEMES = ("slp1", "hk", "itrans", "velthuis", "wx")
_HYPHEN = re.compile(r"(?<=\S)[-\u2010\u2011](?=\S)")
_DOUBLED = re.compile("r(" + "|".join(f"{a}{b}" for a,
                                      b in ("kk", "gg", "cc", "jj", "ww", "qq", "tt", "dd", "pp", "bb", "yy", "vv", "ll", "mm", "nn", "RR",
                                                       "kK", "gG", "cC", "jJ", "wW", "qQ", "tT", "dD", "pP", "bB")) + ")")
_BREATH = re.compile("H([Szs])")
_OPENING = re.compile(r"(?:^|[.?!|\n])\W*[A-Z](?=[A-Za-z])")    # the first letter of a sentence
_INITIAL = re.compile(r"\b[A-Z](?=[A-Za-z])")
_CH_DOUBLED = re.compile("cCh|chch|cch")           # gacChati, gachchhati ... all mean cC; ITRANS itself writes chCh


class Typed(NamedTuple):
    readings: list[str]                            # SLP1, words parted by single spaces
    plain: bool                                    # Latin letters without marks: long vowels, retroflexes ... are not visible


@lru_cache(maxsize=512)
def read(answer: str) -> Typed:
    """Latin letters are read in every usual scheme: on a word or two nobody can tell which one was meant."""
    answer = _HYPHEN.sub("", unicodedata.normalize("NFC", answer)).strip()
    script = text.detect(answer)
    if script in ("devanagari", "iast"):
        return Typed([words(text.to_slp1(answer, script))], False)
    found: list[str] = []
    plain = False
    for spelling in _without_capitals(answer):
        script = text.detect(spelling)
        plain = plain or script == "plain" and spelling.islower()
        spelling = _CH_DOUBLED.sub("chCh", spelling) if re.search("cCh|chch|cchh", spelling) else spelling
        found += [words(text.to_slp1(spelling, s)) for s in dict.fromkeys([*([script] if script != "plain" else []), *_SCHEMES])]
    return Typed(list(dict.fromkeys(f for f in found if f)), plain)


def _without_capitals(answer: str) -> list[str]:
    """The text as typed, and before it what was meant if the capitals are only those of a sentence, a name or the
    keyboard: "Adya" is adya to its writer, though A is a long vowel in the schemes. A single letter is left alone."""
    if len(answer) < 3:
        return [answer]
    if answer.isupper():
        return [answer.lower(), answer]
    first = _OPENING.sub(lambda m: m[0].lower(), answer)
    every = _INITIAL.sub(lambda m: m[0].lower(), answer)
    return list(dict.fromkeys([every, first, answer]))


def words(slp1: str) -> str:
    """Only words, each in our spelling of nasals: grAmaM -> grAmam, saMgIta -> saNgIta."""
    kept = "".join(c if c in LETTERS else " " for c in slp1)
    return " ".join(w for w in (text.normalize(w.replace("~", "M")) for w in kept.split()) if w.strip("'"))


def fold(slp1: str) -> str:
    """Spellings that are equally right: karttA and kartA, niHSabda and niSSabda."""
    slp1 = _DOUBLED.sub(lambda m: "r" + m[1][1], slp1)
    return _BREATH.sub(lambda m: m[1] * 2, slp1)


# ------------------------------------------------------------------ Latin letters without marks

_PLAIN = [("kz", "ks"), ("jY", "gy"), ("f", "ri"), ("F", "ri"), ("x", "li"), ("C", "c"), ("c", "c"), ("Y", "n"), ("N", "n"), ("R", "n"), ("M", "n"),
          ("m", "n"),
          ("S", "s"), ("z", "s"), ("w", "t"), ("W", "t"), ("T", "t"), ("q", "d"), ("Q", "d"), ("D", "d"), ("K", "k"), ("G", "g"), ("J", "j"),
          ("P", "p"), ("B", "b"), ("A", "a"), ("I", "i"), ("U", "u"), ("E", "ai"), ("O", "au"), ("H", ""), ("'", "")]
_LOOSE = [("chh", "c"), ("ch", "c"), ("sh", "s"), ("x", "ks"), ("jn", "gy"), ("jny", "gy"), ("aa", "a"), ("ee", "i"), ("ii", "i"), ("oo", "u"),
          ("uu", "u"),
          ("ru", "ri"), ("w", "v"), ("m", "n"), ("'", "")]


def outline(slp1: str) -> str:
    """The word as someone without a Sanskrit keyboard would write it, as coarse as can be."""
    for a, b in _PLAIN:
        slp1 = slp1.replace(a, b)
    return _squeeze(slp1.replace("ru", "ri"))


def plain_outline(latin: str) -> str:
    latin = "".join(c for c in latin.lower() if c.isalpha() or c == " ")
    latin = re.sub(r"(?<=[kgcjtdpb])h", "", latin.replace("chh", "c").replace("ch", "c"))
    for a, b in _LOOSE:
        latin = latin.replace(a, b)
    latin = re.sub(r"(?<=[aiueo])h(?=[aiueo]?( |$))[aiueo]?", "", latin)       # balakah, balakaha: a spoken visarga
    return _squeeze(latin)


def _squeeze(word: str) -> str:
    return re.sub(r"(.)\1+", r"\1", word.replace(" ", ""))


def is_vowel(c: str) -> bool:
    return bool(c) and c in VOWELS


def is_consonant(c: str) -> bool:
    return bool(c) and c in CONSONANTS

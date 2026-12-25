"""The shape of a word before a pause: only vowels and k w t p N n m H may stand at the end (notes 02 section 2)."""

from __future__ import annotations

from functools import lru_cache

from ..text.sounds import STOPS, VOWELS, aspirated, voiceless
from .lists import LONG_IN_PAUSE

# j and h behave by root (8.2.30-36, 8.2.62-63); matched at the end of the stem.
J_TO_W = ("yaj", "sfj", "mfj", "rAj", "BrAj", "Brasj", "Brajj", "vrAj", "mArj")            # samrAw, but Bizaj -> Bizak
S_TO_K = ("diS", "dfS", "spfS")                                                             # kvin words
Z_TO_K = ("daDfz",)
H_TO_K = ("duh", "dah", "dih", "druh", "uzRih", "muh", "snih", "snuh")                      # Duk; druh also Druw (8.2.33)
H_TO_T = ("nah",)                                                                           # upAnat
VAS_TO_T = ("vidvas", "anaquh", "anaqvah", "sraMs", "DvaMs")                                # 8.2.72


@lru_cache(maxsize=65536)
def pausa(slp1: str) -> str:
    """vAc -> vAk, tad -> tat, rAmas -> rAmaH, punar -> punaH, budD -> But, ahaM -> aham.

    The voiceless final is given (vAk; vAg is also allowed, 8.4.56). Give a finished word or a bare stem, not a
    stem that still needs an ending: rAjan stays rAjan.
    """
    if not slp1 or slp1[-1] in VOWELS or slp1[-1] in "Hn'":
        return slp1
    if slp1[-1] == "M":
        return slp1[:-1] + "m"
    if slp1 == "praSAm":
        return "praSAn"                                                                     # 8.2.64
    if slp1 in LONG_IN_PAUSE:
        return LONG_IN_PAUSE[slp1]
    word = _single_final(slp1)
    if word[-1] == "Y":
        return word[:-1] + "N"                                                              # prAYc -> prAN (8.2.62)
    last = word[-1]
    if last in VOWELS or last in "NRnmHl~":
        return word
    if word.endswith(VAS_TO_T):
        return "anaqut" if word.startswith("anaq") else word[:-1].rstrip("M") + "t"
    if last in "sr":
        return word[:-1] + "H"
    if last in "cCjJ":
        return word[:-1] + ("w" if last in "CJ" or word.endswith(J_TO_W) and not word.endswith("tyaj") else "k")
    if last in "Sz":
        return word[:-1] + ("k" if word.endswith(S_TO_K) or word.endswith(Z_TO_K) else "w")
    if last == "h":
        if word.endswith(H_TO_T):
            return word[:-1] + "t"
        return _breath_moves(word[:-1]) + ("k" if word.endswith(H_TO_K) else "w")
    if last in "GJQDB":
        return _breath_moves(word[:-1]) + voiceless(last)
    if last in STOPS:
        return word[:-1] + voiceless(last)
    return word


def _single_final(word: str) -> str:
    """Drop surplus final consonants from the right; after r a stop stays (8.2.23-24)."""
    while len(word) > 1 and word[-1] not in VOWELS and word[-2] not in VOWELS and word[-2] not in "MH~":
        if word[-2] == "r" and word[-1] in STOPS:
            break
        if word[-2:] == "kz":
            return word[:-2] + "w"                                                          # 8.2.29
        word = word[:-1]
    return word


def _breath_moves(rest: str) -> str:
    """buD -> But, duh -> Duk: a root in b g d q takes over the breath its end loses (8.2.37)."""
    for i in range(len(rest) - 1, -1, -1):
        if rest[i] in VOWELS:
            onset = i - 1
            if onset >= 0 and rest[onset] == "r":
                onset -= 1
            if onset >= 0 and rest[onset] in "bgdq":
                return rest[:onset] + aspirated(rest[onset]) + rest[onset + 1 :]
            break
    return rest



"""One key for the spellings of a word, so that our lemmas and forms find those of DCS.

DCS writes saṃgam, tatas, punar, mahant, pracch, pattra; we write saṅgam (see text.normalize), and a dictionary may
write tataḥ, punaḥ, mahat, prach, patra. Both sides go through `key`. Only spelling habits are levelled. Homonyms are
not: they stay apart by id and word class.
"""

from __future__ import annotations

import re

from ..contracts import Pos
from ..text import normalize

_DOUBLED = re.compile(r"t(?=t[rv])|(?<=r)([tdkgjRmyvlDTGB])(?=\1)")      # pattra, sattva, vArttA
_PRONOUNS = {"asmad": "mad", "yuzmad": "tvad", "kim": "ka", "uBa": "uB"}
_A_STEM = re.compile(
    r"(AByAm|AByaH|eByaH|AnAm|ARAm|ayoH|asya|AyAH|AyAm|AyE|Aya|ayA|ena|eRa|Ani|ARi|ezu|Asu|EH|AH|At|An|aH|am|Am|O|E|e|A|a)$"
)


def key(slp1: str, pos: Pos | None) -> str:
    """`pos` None is for inflected forms, where only nasals and doubled letters are levelled."""
    word = _DOUBLED.sub("", slp1.replace("cC", "C"))
    if pos == "pron":
        word = _PRONOUNS.get(word, word)
    if pos == "ind" and word[-1:] in ("s", "r"):
        word = word[:-1] + "H"
    if pos == "ind" and word[-1:] == "d":          # DCS: ced, kvacid, kadAcid
        word = word[:-1] + "t"
    if pos in ("n", "adj", "name", "num", "pron"):
        word = re.sub(r"ant$", "at", word)
    return normalize(word)


def a_stem(form: str) -> str | None:
    """The stem of a form declined like rAma, Pala or SAlA: gatena, gatAyAH give gata."""
    cut = _A_STEM.sub("", form)
    return None if cut == form or not cut else cut + "a"

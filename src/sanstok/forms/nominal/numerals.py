"""Numerals. Tables and use: note 08, section A2.

1-4 agree with the noun; 5-19 have one set of forms for all genders and are plural; from 20 on a
numeral is a noun, normally singular: viMSati, triMSat f., Sata, sahasra n."""

from __future__ import annotations

from dataclasses import replace

from . import vowel_stems
from .notation import Cells, parse

_DVI_M = """
- | dvO+ 7.2.102 | -
- | dvO+ 7.2.102 | -
- | dvA+ByAm 7.2.102 7.3.102 | -
- | dvA+ByAm 7.2.102 7.3.102 | -
- | dvA+ByAm 7.2.102 7.3.102 | -
- | dve+os 7.2.102 7.3.104 | -
- | dve+os 7.2.102 7.3.104 | -
- | - | -
"""
_DVI_FN = _DVI_M.replace("dvO+ 7.2.102", "dva+I 7.2.102 7.1.19")
_TRI_M = """
- | - | tre+as 7.3.109
- | - | trI+n 6.1.102 6.1.103
- | - | tri+Bis
- | - | tri+Byas
- | - | tri+Byas
- | - | trayA+nAm 7.1.53 7.1.54 6.4.3
- | - | tri+su
- | - | tre+as 7.3.109
"""
_TRI_N = _TRI_M.replace("tre+as 7.3.109", "trI+ni 7.1.20 7.1.72 6.4.8").replace(
    "trI+n 6.1.102 6.1.103", "trI+ni 7.1.20 7.1.72 6.4.8")
_FOUR_M = """
- | - | catvAr+as 7.1.98
- | - | catur+as
- | - | catur+Bis
- | - | catur+Byas
- | - | catur+Byas
- | - | catur+nAm 7.1.55 / caturR+nAm 7.1.55 8.4.46
- | - | catur+su
- | - | catvAr+as 7.1.98
"""
_FOUR_N = _FOUR_M.replace("catvAr+as 7.1.98", "catvAr+i 7.1.20 7.1.98").replace(
    "catur+as", "catvAr+i 7.1.20 7.1.98")
# tisf, catasf: r before a vowel (7.2.100), and the f stays short before -nAm (6.4.4).
_TISR = """
- | - | {0}r+as 7.2.99 7.2.100
- | - | {0}r+as 7.2.99 7.2.100
- | - | {0}f+Bis 7.2.99
- | - | {0}f+Byas 7.2.99
- | - | {0}f+Byas 7.2.99
- | - | {0}f+nAm 7.2.99 7.1.54 6.4.4
- | - | {0}f+su 7.2.99
- | - | {0}r+as 7.2.99 7.2.100
"""
_FIVE = """
- | - | ~a+ 7.1.22 8.2.7
- | - | ~a+ 7.1.22 8.2.7
- | - | ~a+Bis 8.2.7
- | - | ~a+Byas 8.2.7
- | - | ~a+Byas 8.2.7
- | - | ~A+nAm 7.1.55 6.4.7
- | - | ~a+su 8.2.7
- | - | ~a+ 7.1.22 8.2.7
"""
_EIGHT = """
- | - | azwO+ 7.2.84 7.1.21 / azwa+ 7.1.22 8.2.7 !usual
- | - | azwO+ 7.2.84 7.1.21 / azwa+ 7.1.22 8.2.7 !usual
- | - | azwa+Bis 8.2.7 / azwA+Bis 7.2.84 !usual
- | - | azwa+Byas 8.2.7 / azwA+Byas 7.2.84 !usual
- | - | azwa+Byas 8.2.7 / azwA+Byas 7.2.84 !usual
- | - | azwA+nAm 7.1.55 7.2.84
- | - | azwa+su 8.2.7 / azwA+su 7.2.84 !usual
- | - | azwO+ 7.2.84 7.1.21 / azwa+ 7.1.22 8.2.7 !usual
"""
_SIX = """
- | - | zaw+ 7.1.22 8.2.39
- | - | zaw+ 7.1.22 8.2.39
- | - | zaq+Bis 8.2.39
- | - | zaq+Byas 8.2.39
- | - | zaq+Byas 8.2.39
- | - | zaR+RAm 7.1.55 8.4.41 8.4.45
- | - | zaw+su 8.2.39 8.4.55 / zawt+su 8.3.29
- | - | zaw+ 7.1.22 8.2.39
"""

_TABLES = {
    "dvi": {"m": _DVI_M, "f": _DVI_FN.replace("7.1.19", "7.1.18"), "n": _DVI_FN},
    "tri": {"m": _TRI_M, "f": _TISR.format("tis"), "n": _TRI_N},
    "catur": {"m": _FOUR_M, "f": _TISR.format("catas"), "n": _FOUR_N},
}
TENS = ("viMSati", "triMSat", "catvAriMSat", "paYcASat", "zazwi", "saptati", "aSIti", "navati")
_TEN_ENDINGS = (*TENS, "ASIti", "Ravati")                                         # ekASIti 81, zaRRavati 96
_GENDERLESS = ("paYcan", "zaz", "saptan", "azwan", "navan")


def is_genderless(stem: str) -> bool:
    return stem in _GENDERLESS or stem.endswith(("daSan", "zoqaSan"))


def is_ten(stem: str) -> bool:
    """20 ... 99: a feminine noun."""
    return stem.endswith(_TEN_ENDINGS)


def is_special(stem: str) -> bool:
    return stem in _TABLES or stem == "eka" or is_genderless(stem)


def cells(stem: str, gender: str) -> Cells:
    if stem == "eka":
        return _eka(gender)
    if stem in _TABLES:
        return parse(_TABLES[stem][gender])
    if stem == "zaz":
        return parse(_SIX)
    if stem == "azwan":
        return parse(_EIGHT)
    return parse(_FIVE.replace("~", stem[:-2]))


def _eka(gender: str) -> Cells:
    """Singular "one"; plural "some"; the dual is disputed (Kale allows it, Whitney has none)."""
    out = vowel_stems.cells("pron_m", "eka", gender)
    marks = {2: ("rare", "eka_dual"), 3: ("permitted", "eka_plural")}
    for (case, number), options in out.items():
        if case == 8:
            out[case, number] = ()
        elif number in marks:
            status, note = marks[number]
            out[case, number] = tuple(replace(r, status=status, note=note) for r in options)
    return out


def as_units(table: Cells) -> Cells:
    """Dual and plural of 20 ... 90 mean "two twenties, scores" (note 08, A2)."""
    return {key: tuple(replace(r, status="permitted", note="scores") if key[1] > 1 else r for r in options)
            for key, options in table.items()}

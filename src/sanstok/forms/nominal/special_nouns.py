"""Nouns with a table of their own. Notation: see `notation`. Rules and counts: note 03, sections 2.8, 3 and 9.

A table given for "mf" serves both genders. `add` puts a second, optional stem beside the usual one."""

from __future__ import annotations

from . import consonant_stems, vowel_stems
from .notation import Cells, Recipe, fill, merge

_SAKHI = """
saK+A 7.1.93                 | saKAy+O 7.1.92       | saKAy+as 7.1.92
saKAy+am 7.1.92              | =                    | saKI+n 6.1.102 6.1.103
saKi+A                       | saKi+ByAm            | saKi+Bis
saKi+e                       | =                    | saKi+Byas
saKi+us 6.1.112              | =                    | =
saKi+us 6.1.112              | saKi+os              | saKI+nAm 7.1.54 6.4.3
saKi+O 7.3.118               | =                    | saKi+su
saKe+ 7.3.108                | 1                    | 1
"""
_PATI = """
pati+s                       | patI+ 6.1.102        | pate+as 7.3.109
pati+m 6.1.107               | =                    | patI+n 6.1.102 6.1.103
pati+A 1.4.8 / pati+nA 7.3.120 #pati | pati+ByAm | pati+Bis
pati+e 1.4.8 / pate+e 7.3.111 #pati  | =        | pati+Byas
pati+us 6.1.112 / pate+s 7.3.111 6.1.110 #pati | = | =
pati+us 6.1.112 / pate+s 7.3.111 6.1.110 #pati | pati+os | patI+nAm 7.1.54 6.4.3
pati+O 7.3.118 / pat+O 7.3.119 #pati | =            | pati+su
pate+ 7.3.108                | 1                    | 1
"""
_KROSHTU = """
krozw+A 7.1.95               | krozwAr+O 7.1.95     | krozwAr+as 7.1.95
krozwAr+am 7.1.95            | =                    | krozwU+n 6.1.102 6.1.103
krozwf+A 7.1.97 / krozwu+nA 7.3.120 | krozwu+ByAm   | krozwu+Bis
krozwf+e 7.1.97 / krozwo+e 7.3.111  | =             | krozwu+Byas
krozwu+s 7.1.97 6.1.111 / krozwo+s 7.3.111 6.1.110 | = | =
krozwu+s 7.1.97 6.1.111 / krozwo+s 7.3.111 6.1.110 | krozwf+os 7.1.97 / krozwu+os | krozwU+nAm 7.1.54 6.4.3
krozwar+i 7.1.97 7.3.110 / krozw+O 7.3.119 | =      | krozwu+su
krozwo+ 7.3.108              | 1                    | 1
"""
_STRI = """
strI+ 6.1.68                 | striy+O 6.4.79       | striy+as 6.4.79
striy+am 6.4.79 / strI+m 6.4.80 6.1.107 | =         | striy+as 6.4.79 / strI+s 6.4.80 6.1.102
striy+A 6.4.79               | strI+ByAm            | strI+Bis
striy+E 6.4.79 7.3.112       | =                    | strI+Byas
striy+As 6.4.79 7.3.112      | =                    | =
striy+As 6.4.79 7.3.112      | striy+os 6.4.79      | strI+nAm 7.1.54
striy+Am 6.4.79 7.3.116      | =                    | strI+su
stri+ 7.3.107                | 1                    | 1
"""
# paTin, maTin, fBukzin: @ is panT, manT, fBukz.
_PATHIN = """
@A+s 7.1.85                  | @An+O 7.1.86 7.1.87  | @An+as 7.1.86 7.1.87
@An+am 7.1.86 7.1.87         | =                    | ~+as 7.1.88
~+A 7.1.88                   | ~i+ByAm 8.2.7        | ~i+Bis 8.2.7
~+e 7.1.88                   | =                    | ~i+Byas 8.2.7
~+as 7.1.88                  | =                    | =
~+as 7.1.88                  | ~+os 7.1.88          | ~+Am 7.1.88
~+i 7.1.88                   | =                    | ~i+su 8.2.7
@A+s 7.1.85                  | 1                    | 1
"""
_PUMS = """
pumAn+ 7.1.89 6.1.68 8.2.23  | pumAMs+O 7.1.89      | pumAMs+as 7.1.89
pumAMs+am 7.1.89             | =                    | puMs+as
puMs+A                       | pum+ByAm 8.2.23 / puM+ByAm 8.3.23 !usual | pum+Bis 8.2.23 / puM+Bis 8.3.23 !usual
puMs+e                       | =                    | pum+Byas 8.2.23 / puM+Byas 8.3.23 !usual
puMs+as                      | =                    | =
puMs+as                      | puMs+os              | puMs+Am
puMs+i                       | =                    | puM+su 8.2.23 8.3.23
puman+ 7.1.89 6.1.68 8.2.23  | 1                    | 1
"""
_AHAN = """
ahar+ 7.1.23 8.2.69          | ahan+I 7.1.19 6.4.136 / ahn+I 7.1.19 6.4.134 | ahAn+i 7.1.20 6.4.8
1                            | 1                    | 1
ahn+A 6.4.134                | aho+ByAm 8.2.68 6.1.114 | aho+Bis 8.2.68 6.1.114
ahn+e 6.4.134                | =                    | aho+Byas 8.2.68 6.1.114
ahn+as 6.4.134               | =                    | =
ahn+as 6.4.134               | ahn+os 6.4.134       | ahn+Am 6.4.134
ahan+i 6.4.136 / ahn+i 6.4.134 !usual | ahn+os 6.4.134 | ahaH+su 8.2.68 8.3.15 / ahas+su 8.2.68 8.3.36 !usual
ahar+ 7.1.23 8.2.69          | 1                    | 1
"""
# Svan, yuvan, maGavan: like rAjan with their own weakest stem (6.4.133).
_ARVAN = """
arvA+ 6.4.8 6.1.68 8.2.7     | arvant+O 6.4.127 7.1.70 | arvant+as 6.4.127 7.1.70
arvant+am 6.4.127 7.1.70     | =                    | arvat+as 6.4.127
arvat+A 6.4.127              | arvad+ByAm 6.4.127   | arvad+Bis 6.4.127
arvat+e 6.4.127              | =                    | arvad+Byas 6.4.127
arvat+as 6.4.127             | =                    | =
arvat+as 6.4.127             | arvat+os 6.4.127     | arvat+Am 6.4.127
arvat+i 6.4.127              | =                    | arvat+su 6.4.127
arvan+ 6.1.68 8.2.8          | 1                    | 1
"""
_AP = """
- | - | Ap+as 6.4.11
- | - | ap+as
- | - | ad+Bis 7.4.48
- | - | ad+Byas 7.4.48
- | - | ad+Byas 7.4.48
- | - | ap+Am
- | - | ap+su
- | - | Ap+as 6.4.11
"""
_ANADUH = """
anaqvAn+ 7.1.98 7.1.82 6.1.68 8.2.23 | anaqvAh+O 7.1.98 | anaqvAh+as 7.1.98
anaqvAh+am 7.1.98            | =                    | anaquh+as
anaquh+A                     | anaqud+ByAm 8.2.72   | anaqud+Bis 8.2.72
anaquh+e                     | =                    | anaqud+Byas 8.2.72
anaquh+as                    | =                    | =
anaquh+as                    | anaquh+os            | anaquh+Am
anaquh+i                     | =                    | anaqut+su 8.2.72 8.4.55
anaqvan+ 7.1.99 7.1.82 6.1.68 8.2.23 | 1            | 1
"""
_DIV = """
dyO+s 7.1.84                 | div+O                | div+as
div+am                       | =                    | div+as
div+A                        | dyu+ByAm 6.1.131     | dyu+Bis 6.1.131
div+e                        | =                    | dyu+Byas 6.1.131
div+as                       | =                    | =
div+as                       | div+os               | div+Am
div+i                        | =                    | dyu+su 6.1.131
dyO+s 7.1.84                 | 1                    | 1
"""
_DOS = """
dos+ 6.1.68 8.2.66           | doz+O                | doz+as
doz+am                       | =                    | doz+as
doz+A                        | dor+ByAm 8.2.66      | dor+Bis 8.2.66
doz+e                        | =                    | dor+Byas 8.2.66
doz+as                       | =                    | =
doz+as                       | doz+os               | doz+Am
doz+i                        | =                    | doH+su 8.2.66 8.3.15 / doz+su 8.2.66 8.3.36 !usual
dos+ 6.1.68 8.2.66           | 1                    | 1
"""
# akzi, asTi, daDi, sakTi: -i, but -an- before vowels from the instrumental on (7.1.75).
_AKSHI = """
~i+ 7.1.23                   | ~i+nI 7.1.19 7.1.73  | ~I+ni 7.1.20 7.1.72 6.4.8
1                            | 1                    | 1
~n+A 7.1.75 6.4.134          | ~i+ByAm              | ~i+Bis
~n+e 7.1.75 6.4.134          | =                    | ~i+Byas
~n+as 7.1.75 6.4.134         | =                    | =
~n+as 7.1.75 6.4.134         | ~n+os 7.1.75 6.4.134 | ~n+Am 7.1.75 6.4.134
~n+i 7.1.75 6.4.134 / ~an+i 7.1.75 6.4.136 | =      | ~i+su
~i+ 7.1.23 / ~e+ 7.3.108     | 1                    | 1
"""
_JARAS = """
- | jaras+O 7.2.101 | jaras+as 7.2.101
jaras+am 7.2.101 | jaras+O 7.2.101 | jaras+as 7.2.101
jaras+A 7.2.101 | - | -
jaras+e 7.2.101 | - | -
jaras+as 7.2.101 | - | -
jaras+as 7.2.101 | jaras+os 7.2.101 | jaras+Am 7.2.101
jaras+i 7.2.101 | jaras+os 7.2.101 | -
- | jaras+O 7.2.101 | jaras+as 7.2.101
"""
_MAS = """
- | - | -
- | - | mAs+as
mAs+A | mA+ByAm 8.2.66 | mA+Bis 8.2.66
mAs+e | = | mA+Byas 8.2.66
mAs+as | = | =
mAs+as | mAs+os | mAs+Am
mAs+i | = | mAH+su 8.2.66 8.3.15 / mAs+su 8.2.66 8.3.36
- | - | -
"""

_LIKE_RAJAN = {"Svan": "Sun", "yuvan": "yUn", "maGavan": "maGon"}
_PATHIN_STRONG = {"paTin": "panT", "maTin": "manT", "fBukzin": "fBukz"}
_AKSHI_STEMS = ("akzi", "asTi", "daDi", "sakTi")
_AGELESS = ("ajara", "nirjara")
_NO_FINAL_S = ("uSanas", "anehas", "purudaMSas")
PUMS = ("puMs", "pums", "pumas")

# 6.1.63 and its varttika: full stem -> (short stem, its class, status). Counts in note 03, 3.12:
# only hfd, niS and mAs are alive outside Vedic texts, and mostly in the boxes named in paradigm._USUAL.
SHORT_STEMS = {
    "pAda": ("pad", "stop", "permitted"), "danta": ("dat", "stop", "rare"), "mAsa": ("mAs", "mAs", "permitted"),
    "yUza": ("yUzan", "an", "rare"), "hfdaya": ("hfd", "stop", "permitted"), "udaka": ("udan", "an", "rare"),
    "Asya": ("Asan", "an", "rare"), "asfj": ("asan", "an", "rare"), "yakft": ("yakan", "an", "rare"),
    "Sakft": ("Sakan", "an", "rare"), "nAsikA": ("nas", "as", "rare"), "niSA": ("niS", "niS", "permitted"),
    "pftanA": ("pft", "stop", "rare"), "doz": ("dozan", "an", "rare"), "sAnu": ("snu", "u", "rare"),
}

_TABLES = {"saKi": _SAKHI, "pati": _PATI, "krozwu": _KROSHTU, "arvan": _ARVAN, "anaquh": _ANADUH, "doz": _DOS}
_MASCULINE = {*_TABLES, *_LIKE_RAJAN, *_PATHIN_STRONG, *PUMS}


def is_special(stem: str, gender: str) -> bool:
    if stem in _MASCULINE:
        return gender == "m"
    if stem in _AKSHI_STEMS or stem == "ahan":
        return gender == "n"
    if stem in _AGELESS and gender == "f":
        return False
    if stem in SHORT_STEMS and stem[-1] == "a" and gender == "f":        # danta, pAda: no feminine in short -a
        return False
    if stem in ("strI", "ap", "jarA", "niSA", "nAsikA", "pftanA"):
        return gender == "f"
    return stem in ("go", "dyo", "nO", "glO", "rE", "div", *_AGELESS, *_NO_FINAL_S, *SHORT_STEMS)


def cells(stem: str, gender: str, adjectival: bool = False) -> Cells | None:
    if not is_special(stem, gender):
        return None
    if stem in SHORT_STEMS:
        return _with_short_stem(stem, gender, adjectival)
    if stem in _LIKE_RAJAN:
        out = fill(consonant_stems.TABLES["an", "m"], stem[:-2], _LIKE_RAJAN[stem], ("6.4.133",))
        out[7, 1] = out[7, 1][:1]
        if stem == "maGavan":
            out = merge(out, consonant_stems.cells("mat", "maGavat", "m"), "permitted", "maghavat")
        return out
    if stem in _PATHIN_STRONG:
        return fill(_PATHIN.replace("@", _PATHIN_STRONG[stem]), stem[:-2])
    if stem in _AKSHI_STEMS:
        return fill(_AKSHI, stem[:-1])
    if stem in _NO_FINAL_S:
        return _ushanas(stem, gender)
    if stem in ("jarA", *_AGELESS):
        base = vowel_stems.cells("A" if stem == "jarA" else "a", stem, gender)
        jaras = fill(_JARAS.replace("jaras", stem[:-1] + "as"), "")
        if gender == "n":
            as_neuter = consonant_stems.cells("as", stem[:-1] + "as", "n")
            jaras |= {(c, n): as_neuter[1, n] if n > 1 else jaras[2, 1] for c in (1, 2, 8) for n in (1, 2, 3)}
            jaras[1, 1] = jaras[8, 1] = ()
        return merge(base, jaras, "permitted", "jaras")
    if stem in PUMS:
        return fill(_PUMS, "")
    if stem in ("go", "dyo"):
        return fill(vowel_stems.GO, stem[:-1])
    if stem in ("nO", "glO"):
        return fill(vowel_stems.NAU, stem[:-1])
    if stem == "rE":
        return fill(vowel_stems.RAI, "r")
    return fill({"strI": _STRI, "ahan": _AHAN, "ap": _AP, "div": _DIV, **_TABLES}[stem], "")


def _ushanas(stem: str, gender: str) -> Cells:
    """N sg. uSanA without -H (7.1.94); three vocatives for uSanas alone (SK on 7.1.89)."""
    out = consonant_stems.cells("as", stem, gender)
    if gender == "n":
        return out
    base = stem[:-2]
    out[1, 1] = (Recipe(base + "A", "", ("7.1.94", "6.1.68")),)
    if stem == "uSanas":
        out[1, 1] += (Recipe(base + "As", "", ("6.4.14",), "rare", "ushanah"),)
        out[8, 1] = tuple(Recipe(shape, "", ("7.1.94", "6.1.68")) for shape in (base + "an", base + "as", base + "a"))
    return out


def _with_short_stem(stem: str, gender: str, adjectival: bool) -> Cells:
    short, klass, status = SHORT_STEMS[stem]
    if stem == "doz":
        full = fill(_DOS, "")
    elif stem[-1] in "aAu":
        full = vowel_stems.cells("a" if stem[-1] == "a" else stem[-1], stem, gender, adjectival)
    else:
        full = consonant_stems.cells("stop", stem, gender)
    extra = _short_cells(short, klass, gender)
    extra = {key: options for key, options in extra.items() if key > (2, 2) and key[0] != 8}
    return merge(full, extra, status, "short_stem")


def _short_cells(short: str, klass: str, gender: str) -> Cells:
    if klass == "mAs":
        out = fill(_MAS, "")
    elif klass == "u":
        out = vowel_stems.cells("u", short, gender, True)
    else:
        out = consonant_stems.cells("stop" if klass == "niS" else klass, short, gender)
    if klass == "niS":                       # niqByAm or nijByAm; niwsu, nicSu or nicCu
        for key in ((3, 2), (4, 2), (5, 2), (3, 3), (4, 3), (5, 3)):
            out[key] += (Recipe("nij", out[key][0].ending),)
        out[7, 3] += (Recipe("nic", "Cu"), Recipe("nic", "Su"))
    return {key: tuple(Recipe(r.stem, r.ending, ("6.1.63", *r.rules)) for r in options) for key, options in out.items()}

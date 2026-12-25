"""Pronouns. Notation: see `notation`. Tables: note 03, section 7. They have no vocative."""

from __future__ import annotations

from dataclasses import replace

from . import vowel_stems
from .notation import Cells, Recipe, fill, merge, parse
from .sounds import finish

_ASMAD = """
aham+ 7.2.94                 | AvAm+ 7.2.88         | vayam+ 7.2.93
mAm+ 7.2.87 / mA+ 8.1.23 !usual #enclitic | AvAm+ 7.2.87 / nO+ 8.1.20 !usual #enclitic | asmAn+ 7.2.87 / nas+ 8.1.21 !usual #enclitic
mayA+ 7.2.89                 | AvAByAm+ 7.2.86      | asmABis+ 7.2.86
mahyam+ 7.2.95 / me+ 8.1.22 !usual #enclitic | AvAByAm+ 7.2.86 / nO+ 8.1.20 !usual #enclitic | asmaByam+ 7.1.30 / nas+ 8.1.21 !usual #enclitic
mat+ 7.1.32 / mattas+ 5.4.44 !usual #tas | AvAByAm+ 7.2.86 | asmat+ 7.1.31
mama+ 7.2.96 / me+ 8.1.22 !usual #enclitic | Avayos+ 7.2.89 / nO+ 8.1.20 !usual #enclitic | asmAkam+ 7.1.33 / nas+ 8.1.21 !usual #enclitic
mayi+ 7.2.89                 | Avayos+ 7.2.89       | asmAsu+ 7.2.86
- | - | -
"""
_YUSMAD = """
tvam+ 7.2.94                 | yuvAm+ 7.2.88        | yUyam+ 7.2.93
tvAm+ 7.2.87 / tvA+ 8.1.23 !usual #enclitic | yuvAm+ 7.2.87 / vAm+ 8.1.20 !usual #enclitic | yuzmAn+ 7.2.87 / vas+ 8.1.21 !usual #enclitic
tvayA+ 7.2.89                | yuvAByAm+ 7.2.86     | yuzmABis+ 7.2.86
tuByam+ 7.2.95 / te+ 8.1.22 !usual #enclitic | yuvAByAm+ 7.2.86 / vAm+ 8.1.20 !usual #enclitic | yuzmaByam+ 7.1.30 / vas+ 8.1.21 !usual #enclitic
tvat+ 7.1.32 / tvattas+ 5.4.44 !usual #tas | yuvAByAm+ 7.2.86 | yuzmat+ 7.1.31
tava+ 7.2.96 / te+ 8.1.22 !usual #enclitic | yuvayos+ 7.2.89 / vAm+ 8.1.20 !usual #enclitic | yuzmAkam+ 7.1.33 / vas+ 8.1.21 !usual #enclitic
tvayi+ 7.2.89                | yuvayos+ 7.2.89      | yuzmAsu+ 7.2.86
- | - | -
"""

_IDAM = {
    "m": """
ayam+ 7.2.111                | imO+ 7.2.109         | ime+ 7.2.109 7.1.17
ima+m 7.2.109 6.1.107        | imO+ 7.2.109         | imA+n 7.2.109 6.1.103
an+ena 7.2.112               | A+ByAm 7.2.113       | e+Bis 7.2.113 7.1.11
a+smE 7.2.113 7.1.14         | =                    | e+Byas 7.2.113 7.3.103
a+smAt 7.2.113 7.1.15        | =                    | =
a+sya 7.2.113 7.1.12         | ana+yos 7.2.112      | e+sAm 7.2.113 7.1.52
a+smin 7.2.113 7.1.15        | =                    | e+su 7.2.113 7.3.103
- | - | -
""",
    "f": """
iyam+ 7.2.110                | ime+ 7.2.109 7.1.18  | imA+as 7.2.109
imA+m 7.2.109 6.1.107        | =                    | imA+as 7.2.109
ana+yA 7.2.112               | A+ByAm 7.2.113       | A+Bis 7.2.113
a+syE 7.2.113 7.3.114        | =                    | A+Byas 7.2.113
a+syAs 7.2.113 7.3.114       | =                    | =
a+syAs 7.2.113 7.3.114       | ana+yos 7.2.112      | A+sAm 7.2.113 7.1.52
a+syAm 7.2.113 7.3.114 7.3.116 | =                  | A+su 7.2.113
- | - | -
""",
}
_ADAS = {
    "m": """
asO+ 7.2.107                 | amU+ 8.2.80          | amI+ 8.2.81
amu+m 8.2.80 6.1.107         | amU+ 8.2.80          | amU+n 8.2.80 6.1.103
amu+nA 8.2.80 7.3.120        | amU+ByAm 8.2.80      | amI+Bis 8.2.81
amu+smE 8.2.80 7.1.14        | =                    | amI+Byas 8.2.81
amu+smAt 8.2.80 7.1.15       | =                    | =
amu+sya 8.2.80 7.1.12        | amu+yos 8.2.80       | amI+sAm 8.2.81 7.1.52
amu+smin 8.2.80 7.1.15       | =                    | amI+su 8.2.81
- | - | -
""",
    "f": """
asO+ 7.2.107                 | amU+ 8.2.80          | amU+s 8.2.80
amU+m 8.2.80 6.1.107         | =                    | amU+s 8.2.80
amu+yA 8.2.80                | amU+ByAm 8.2.80      | amU+Bis 8.2.80
amu+syE 8.2.80 7.3.114       | =                    | amU+Byas 8.2.80
amu+syAs 8.2.80 7.3.114      | =                    | =
amu+syAs 8.2.80 7.3.114      | amu+yos 8.2.80       | amU+sAm 8.2.80 7.1.52
amu+syAm 8.2.80 7.3.114 7.3.116 | =                 | amU+su 8.2.80
- | - | -
""",
}
_ENA = {
    "m": "- | - | -\nena+m | enO+ | enA+n 6.1.103\nena+ina 7.1.12 | - | -\n"
         "- | - | -\n- | - | -\n- | enayos+ | -\n- | enayos+ | -\n- | - | -",
    "n": "- | - | -\nenat+ | ena+I 7.1.19 | enA+ni 7.1.20\nena+ina 7.1.12 | - | -\n"
         "- | - | -\n- | - | -\n- | enayos+ | -\n- | enayos+ | -\n- | - | -",
    "f": "- | - | -\nenA+m | ena+I 7.1.18 | enA+as\nene+A 7.3.105 | - | -\n"
         "- | - | -\n- | - | -\n- | enayos+ | -\n- | enayos+ | -\n- | - | -",
}
_KATI = """
- | - | {0}+ 7.1.22
- | - | {0}+ 7.1.22
- | - | {0}+Bis
- | - | {0}+Byas
- | - | {0}+Byas
- | - | {1}+nAm 7.1.55 6.4.3
- | - | {0}+su
- | - | {0}+ 7.1.22
"""

# stem -> the short stem that carries the endings, its nom. sg. m., f. and nom./acc. sg. n.
_TAD = {
    "tad": ("ta", "sas", "sA", "tat"), "etad": ("eta", "ezas", "ezA", "etat"),
    "yad": ("ya", "yas", "yA", "yat"), "kim": ("ka", "kas", "kA", "kim"), "tyad": ("tya", "syas", "syA", "tyat"),
}
_AGAIN = "2.4.34"                              # ena- when the same thing is mentioned again
PERSONAL = {"asmad": _ASMAD, "yuzmad": _YUSMAD}
COUNTING = ("kati", "yati", "tati")
PARTICLES = ("cit", "cana")

# note 03, 7.6
CLASSES = {
    **dict.fromkeys(("anya", "anyatara", "itara", "katara", "katama", "yatara", "yatama", "tatara", "tatama",
                     "ekatama"), "pron_t"),
    **dict.fromkeys(("sarva", "viSva", "eka", "ekatara", "sama", "sima", "tva", "aneka"), "pron_m"),
    **dict.fromkeys(("pUrva", "para", "avara", "dakziRa", "uttara", "apara", "aDara", "sva", "antara"), "pron_free"),
    **dict.fromkeys(("praTama", "carama", "alpa", "arDa", "katipaya", "dvaya", "traya", "dvitaya", "tritaya",
                     "catuzwaya", "paYcataya", "daSataya"), "pron_plural"),
    **dict.fromkeys(("dvitIya", "tftIya"), "pron_order"),
}


def split_particle(stem: str) -> tuple[str, str]:
    """kiMcit -> kim, cit. Any citation form of the word is taken: kaScit, kiYcit, kiMcana ..."""
    for particle in PARTICLES:
        head = stem.removesuffix(particle)
        if head != stem and head in ("ki", "kiM", "kiY", "kim", "kaS", "kas", "kaH"):
            return "kim", particle
    return stem, ""


def is_special(stem: str, gender: str = "") -> bool:
    return (stem in PERSONAL or stem in _TAD or stem in COUNTING
            or stem in ("idam", "adas", "ena", "enad", "uBa", "uBaya", "nema") or split_particle(stem)[1] != "")


def cells(stem: str, gender: str) -> Cells:
    head, particle = split_particle(stem)
    if particle:
        return _with_particle(cells(head, gender), particle)
    if stem in PERSONAL:
        return parse(PERSONAL[stem])
    if stem in COUNTING:
        return parse(_KATI.format(stem, stem[:-1] + "I"))
    if stem in ("ena", "enad"):
        return parse(_ENA[gender])
    if stem in _TAD:
        return _tad(stem, gender)
    if stem == "idam":
        out = _neuter(parse(_IDAM["m"]), "idam", "ime", "imA") if gender == "n" else dict(parse(_IDAM[gender]))
        return _again(out, gender)
    if stem == "adas":
        return _neuter(parse(_ADAS["m"]), "adas", "amU", "amU") if gender == "n" else dict(parse(_ADAS[gender]))
    if stem == "nema":                                   # like sarva, but neme or nemAH (1.1.33)
        out = vowel_stems.cells("pron_m", stem, gender)
        if gender == "m":
            for key in ((1, 3), (8, 3)):
                out[key] += (Recipe("nemA", "s", ("1.1.33", "6.1.102")),)
        return out
    out = vowel_stems.cells("pron_m", stem, gender)
    if stem == "uBa":
        return {key: options if key[1] == 2 else () for key, options in out.items()}
    for key in out:                                      # uBaya
        if key[1] == 2:
            out[key] = tuple(replace(r, status="rare", note="ubhaya") for r in out[key])
    return out


def _tad(stem: str, gender: str) -> Cells:
    short, masculine, feminine, neuter = _TAD[stem]
    out = fill(vowel_stems.TABLES["pron_t" if gender == "n" else "pron", gender], short[:-1])
    if gender == "m":
        rules = ("7.2.106",) if stem not in ("yad", "kim") else ("7.2.103",) if stem == "kim" else ("7.2.102",)
        out[1, 1] = (Recipe(masculine[:-1], "s", rules),)
    elif gender == "f":
        out[1, 1] = (Recipe(feminine, "", ("7.2.106", "6.1.68") if stem not in ("yad", "kim") else ("6.1.68",)),)
    shape = "7.2.103" if stem == "kim" else "7.2.102"                  # tad -> ta-, kim -> ka-
    out = {key: tuple(replace(r, rules=(shape, *(x for x in r.rules if x != shape))) for r in options) if key[0] != 8 else ()
           for key, options in out.items()}
    if gender == "n":
        out[1, 1] = out[2, 1] = (Recipe(neuter, "", ("7.1.23",)),)
    return _again(out, gender) if stem == "etad" else out


def _neuter(table: Cells, nominative: str, dual: str, plural: str) -> Cells:
    out = dict(table)
    rows = ((Recipe(nominative, "", ("7.1.23",)),), (Recipe(dual, "", ("7.1.19",)),),
            (Recipe(plural, "ni", ("7.1.20", "7.1.72")),))
    for number, options in enumerate(rows, 1):
        out[1, number] = out[2, number] = options
    return out


def _again(table: Cells, gender: str) -> Cells:
    again = {key: tuple(replace(r, rules=(_AGAIN, *r.rules)) for r in options)
             for key, options in parse(_ENA[gender]).items()}
    return merge(table, again, "permitted", "again")


# Last sound of the pronoun before c-, and the rule.
_BEFORE_C = {"H": ("S", "8.4.40"), "t": ("c", "8.4.40"), "n": ("MS", "8.3.7"), "m": ("M", "8.3.23")}


def _with_particle(table: Cells, particle: str) -> Cells:
    """kaH + cit = kaScit: the pronoun is inflected, the particle stays."""
    return {key: tuple(_glue(r, particle) for r in options) for key, options in table.items()}


def _glue(r: Recipe, particle: str) -> Recipe:
    word = finish(r.stem, r.ending)[0][0]
    last, rule = _BEFORE_C.get(word[-1], (word[-1], ""))
    return Recipe(word[:-1] + last, particle, (*r.rules, rule) if rule else r.rules)

"""Number words (notes 08, A1 and A3; the names themselves from Kale section 159).

Every name is a stem in SLP1, the usual one first. Above 100 the smaller part goes first with aDika "more by"
(or uttara): 2025 = paYcaviMSatyaDikadvisahasra. Bare compounds such as azwaSata are used only for multiples, since
as sums they can be misread. Only sahasra, lakza and kowi are used above Sata: the older names differ by author.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from typing import Literal, NamedTuple

from .joining import join
from .pausal import pausa
from .shapes import Split

Gender = Literal["m", "f", "n"]
LIMIT = 10**14
UNITS = ((10**7, "kowi", "f"), (10**5, "lakza", "n"), (1000, "sahasra", "n"), (100, "Sata", "n"))

_ONES = {1: "eka", 2: "dvi", 3: "tri", 4: "catur", 5: "paYcan", 6: "zaz", 7: "saptan", 8: "azwan", 9: "navan", 10: "daSan",
         11: "ekAdaSan", 12: "dvAdaSan", 13: "trayodaSan", 14: "caturdaSan", 15: "paYcadaSan", 16: "zoqaSan", 17: "saptadaSan", 18: "azwAdaSan"}
_TENS = {20: "viMSati", 30: "triMSat", 40: "catvAriMSat", 50: "paYcASat", 60: "zazwi", 70: "saptati", 80: "aSIti", 90: "navati", 100: "Sata"}
_BEFORE_TEN = {1: ("eka",), 2: ("dvA", "dvi"), 3: ("trayas", "tri"), 4: ("catur",), 5: ("paYcan",), 6: ("zaz",), 7: ("saptan",),
               8: ("azwA", "azwa"), 9: ("navan",)}
_UNIT_RULE = {"dvA": ("6.3.47",), "azwA": ("6.3.47",), "trayas": ("6.3.48",)}
_ORDINALS = {1: "praTama", 2: "dvitIya", 3: "tftIya", 4: "caturTa", 5: "paYcama", 6: "zazWa", 7: "saptama", 8: "azwama", 9: "navama", 10: "daSama"}
# Spellings Kale prints where visarga rules allow several.
_PRINTED = frozenset("catuHpaYcASat catuzzazwi trayassaptati catussaptati".split())


class Numeral(NamedTuple):
    stem: str
    genders: tuple[Gender, ...]          # all three: it agrees with the noun; one: it is itself a noun of that gender
    feminine: str | None = None          # the feminine stem of an ordinal
    rules: tuple[str, ...] = ()


@lru_cache(maxsize=4096)
def cardinal(n: int) -> list[Numeral]:
    """Every accepted name of n, from 0 up to 10**14 (not included), as stems."""
    if not 0 <= n < LIMIT:
        raise ValueError(f"no agreed Sanskrit name for {n}")
    if n == 0:
        return [Numeral("SUnya", ("n",))]
    if n < 19:
        return [Numeral(_ONES[n], ("m", "f", "n"))]
    if n <= 100:
        return _below_hundred(n)
    return _large(n)


def ordinal(n: int) -> list[Numeral]:
    """First, second ... as masculine stems with their feminine: viMSa and viMSatitama for 20th (5.2.48-58)."""
    if n < 1:
        raise ValueError(f"no ordinal for {n}")
    if n <= 10:
        stem = _ORDINALS[n]
        more = [_ordinal("turIya", "turIyA")] if n == 4 else []
        return [_ordinal(stem, stem[:-1] + ("A" if n <= 3 else "I")), *more]
    out: dict[str, Numeral] = {}
    for name in cardinal(n):
        for stem, rule in _ordinals_of(name.stem, n):
            out.setdefault(stem, _ordinal(stem, stem[:-1] + "I", rule))
    return list(out.values())


def _ordinal(stem: str, feminine: str, *rules: str) -> Numeral:
    return Numeral(stem, ("m", "f", "n"), feminine, rules)


def _ordinals_of(stem: str, n: int) -> list[tuple[str, str]]:
    if stem.endswith(("daSan", "qaSan")):                   # 11 to 19; 16 is zoqaSan. No -tama before 20 (5.2.56)
        return [(stem[:-1], "5.2.48")]
    long = (stem + "tama", "5.2.56" if n < 60 else "5.2.57" if n >= 100 else "5.2.58")
    if n >= 100 or n in (60, 70, 80, 90) and stem == _TENS[n] or stem.endswith("Sata"):
        return [long]
    short = stem[:-2] if stem.endswith("viMSati") else stem[:-1] + ("a" if stem.endswith("ti") or stem.endswith("wi") else "")
    return [(short, "5.2.48"), long]


# ------------------------------------------------------------------ 19 to 100

def _below_hundred(n: int) -> list[Numeral]:
    ten, one = n - n % 10, n % 10
    if one == 0:
        return [_tens(ten, _TENS[ten])]
    out: dict[str, Numeral] = {}
    if n == 19:
        out["navadaSan"] = Numeral("navadaSan", ("m", "f", "n"))
    else:
        for unit in _units_before(one, ten):
            for j in join(unit, _TENS[ten], context="compound"):
                if "wts" not in j.text and not j.text.startswith("catuzp"):
                    out.setdefault(j.text, _tens(ten, j.text, *_UNIT_RULE.get(unit, ()), *j.rules))
    if one == 9:                                              # one less than the next ten: ekonaviMSati
        for less in ("ekona", "Una", "ekAnna"):
            stem = join(less, _TENS[ten + 10], context="compound")[0].text
            out.setdefault(stem, _tens(ten + 10, stem, *(("6.3.76",) if less == "ekAnna" else ())))
    return sorted(out.values(), key=lambda x: x.stem not in _PRINTED)


def _tens(ten: int, stem: str, *rules: str) -> Numeral:
    return Numeral(stem, ("n",) if ten == 100 else ("f",), None, rules)


def _units_before(one: int, ten: int) -> tuple[str, ...]:
    """dvA, trayas, azwA before 20 and 30; either set from 40; the plain set before 80 (6.3.47-49)."""
    forms = _BEFORE_TEN[one]
    if len(forms) == 1 or 40 <= ten and ten != 80:
        return forms
    return forms[1:] if ten == 80 else forms[:1]


# ------------------------------------------------------------------ above 100

def _large(n: int) -> list[Numeral]:
    parts = _parts(n)                                         # smallest first
    gender = next(g for size, _, g in UNITS if n >= size)
    out: dict[str, Numeral] = {}
    for link in ("aDika", "uttara") if len(parts) > 1 else ("",):
        for names in product(*(p[:2] for p in parts)):
            text = names[0]
            for bigger in names[1:]:
                text = _glue(_glue(text, link), bigger)
            out.setdefault(text, Numeral(text, (gender,)))
            if len(out) >= 8:
                break
    return sorted(out.values(), key=lambda x: "uttara" in x.stem or "ottara" in x.stem)


def _parts(n: int) -> list[list[str]]:
    """2025 -> [25 by its names, dvisahasra]. Crores above a hundred are split too, or 105 crore would read as 100 crore + 5."""
    out = []
    for size, name, _ in UNITS:
        count, n = divmod(n, size)
        if count == 1:
            out.append([name])
        elif count > 100:
            out += [[_glue(names[0], name)] for names in _parts(count)[::-1]]
        elif count:
            out.append([_glue(x.stem, name) for x in cardinal(count)[:1]])
    if n:
        out.append([x.stem for x in cardinal(n)])
    return out[::-1]


def _glue(a: str, b: str) -> str:
    return join(a, b, context="compound")[0].text


# ------------------------------------------------------------------ reading a name back

_NOMINATIVES = {
    "ekaH": 1, "ekA": 1, "ekam": 1, "dvO": 2, "dve": 2, "trayaH": 3, "trIRi": 3, "tisraH": 3, "catvAraH": 4, "catvAri": 4, "catasraH": 4,
    "azwO": 8, "SUnyam": 0, "SUnya": 0,
}


@lru_cache(maxsize=1)
def _small() -> dict[str, int]:
    """Every name up to 100, as a stem, in pause form, and in the nominative."""
    out = dict(_NOMINATIVES)
    for n in range(1, 101):
        for name in cardinal(n):
            stem = name.stem
            out[stem] = out[pausa(stem)] = n
            if stem.endswith("n"):
                out[stem[:-1]] = n
            if name.genders == ("f",) and stem.endswith("i"):
                out[stem + "H"] = n
    return out


def number_value(slp1: str) -> int | None:
    """The number a cardinal names, or None. Takes digits, stems, nominatives, and sums with aDika or uttara.

    azwaSata is read as 800. ekaSata is refused: it stands for 100 in some books and 101 in others.
    """
    word = " ".join(slp1.split())
    if word.isdigit():
        return int(word)
    return _value(word)


@lru_cache(maxsize=8192)
def _value(word: str) -> int | None:
    if word in _small():
        return _small()[word]
    if word.endswith(("m", "M", "H")) and word[:-1] in _small() and _small()[word[:-1]] >= 20:
        return _small()[word[:-1]]
    return _sum(word) or _multiple(word)                      # ekADikadviSata is 1 + 200, not 101 x 2 x 100


def _multiple(word: str) -> int | None:
    """dviSata, paYcaviMSatisahasra, daSakowi."""
    bare = word[:-1] if word[-1:] in ("m", "M", "H") else word
    for size, name, _ in UNITS:
        if bare == name:
            return size
        if bare.endswith(name):
            count = _value(bare[: -len(name)].strip())
            if count is None:
                count = next((_small()[x.left] for x in _splits(bare, len(bare) - len(name)) if x.right == name and x.left in _small()), None)
            return count * size if count and count > 1 and " " not in bare else None
    return None


def _sum(word: str) -> int | None:
    """small + aDika + big, as one word or two: paYcADikaSata, paYcADikaM Satam, ekADikAzwaSata."""
    for mark, link in (("Dik", "aDika"), ("ttar", "uttara")):
        found = word.rfind(mark)
        if found < 1:
            continue
        after = found + len(mark)
        for head, rest in _around(word, after, link):
            big = _value(rest)
            if big is None:
                continue
            for i in range(found - 1, max(found - 4, -1), -1):
                for s in _splits(head, i):
                    small = _value(s.left) if s.right == link else None
                    if small is not None and small < big:
                        return small + big
    return None


def _around(word: str, after: int, link: str) -> list[tuple[str, str]]:
    if word[after + 1 : after + 2] in ("m", "M") and " " in word:
        return [(word[: after + 1], word[after + 2 :].strip())]
    return [(s.left, s.right.strip()) for i in (after, after + 1) for s in _splits(word, i) if s.left.endswith(link[1:])]


def _splits(word: str, i: int) -> list[Split]:
    from .splitting import splits
    return splits(word, i, "compound")

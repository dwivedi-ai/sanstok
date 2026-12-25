"""The four complete tables of notes 02 ("02_phonology_sandhi.md"), sections 3, 4 and 5, cell by cell.

Each cell names the usual result and the variants the notes print in brackets or list under the table. The test asks
for exactly that set, so a missing variant and an extra one both fail. A gap follows notes 01 section 5, convention B:
it is written after a vowel, anusvara or visarga, and before no avagraha.
"""

import pytest

from sanstok.sandhi import join

VOWELS = "aAiIuUfeEoO"
VOICED = "gGjJqQdDbBnmyvlh"


def texts(a, b, **kw):
    return [j.text for j in join(a, b, **kw)]


def check(a, b, usual, variants=(), **kw):
    got = texts(a, b, **kw)
    assert got[0] == usual, (a, b, got)
    assert set(got) == {usual, *variants}, (a, b, got)


# ---------------------------------------------------------------- section 3: vowels

VOWEL_GRID = {  # final: results before a A i I u U f e E o O, the final and initial vowel replaced together
    "a": "A A e e o o ar E E O O", "A": "A A e e o o ar E E O O",
    "i": "ya yA I I yu yU yf ye yE yo yO", "I": "ya yA I I yu yU yf ye yE yo yO",
    "u": "va vA vi vI U U vf ve vE vo vO", "U": "va vA vi vI U U vf ve vE vo vO",
    "f": "ra rA ri rI ru rU F re rE ro rO",
}
SHORT = {"a": "a", "A": "a", "i": "i", "I": "i", "u": "u", "U": "u", "f": "f"}


@pytest.mark.parametrize("final", VOWEL_GRID)
def test_simple_vowels(final):
    for initial, result in zip(VOWELS, VOWEL_GRID[final].split(), strict=True):
        variants = set()
        apart = f"t{SHORT[final]} {initial}k"
        if initial == "f":
            variants.add(apart)                                      # V10: brahma fzi
            if final == "f":
                variants.add("tfk")                                  # X14: hotfkAra
        elif result[0] in "yvr":
            variants.add(apart)                                      # V4a: cakri atra
        check("t" + final, initial + "k", f"t{result}k", variants - {f"t{result}k"})


def test_diphthongs():
    for initial in VOWELS:
        rest = initial + "k"
        if initial == "a":
            check("te", rest, "te'k")                                # V5
            check("to", rest, "to'k")
        else:
            check("te", rest, "ta " + rest, {"tay" + rest})          # V6
            check("to", rest, "ta " + rest, {"tav" + rest})          # V7
        check("tE", rest, "tA " + rest, {"tAy" + rest})              # V8
        check("tO", rest, "tAv" + rest, {"tA " + rest})              # V9: v is kept


# ---------------------------------------------------------------- section 4: visarga

LONG = {"a": "A", "i": "I", "u": "U"}
COLUMNS = {"as": ("kaH", False), "As": ("kAH", False), "ar": ("punaH", True), "Ar": ("dvAH", True), **{v: (f"k{v}H", False) for v in "iIuUeEoO"}}


@pytest.mark.parametrize("column", COLUMNS)
def test_visarga(column):
    word, original_r = COLUMNS[column]
    stem = word[:-1]
    turns_r = original_r or column not in ("as", "As")
    for h in VOWELS + VOICED + "rcCwWtTkKpPSzs":
        rest = h + ("k" if h in VOWELS else "ata")
        variants = set()
        if h == "r":
            usual = (stem[:-1] + "o" if column == "as" else stem if column == "As" else stem[:-1] + LONG.get(stem[-1], stem[-1])) + " " + rest
        elif h in VOWELS or h in VOICED:
            if turns_r:
                usual = stem + "r" + rest
            elif h == "a" and column == "as":
                usual = "ko'k"
            elif h in VOWELS:
                usual, variants = f"{stem} {rest}", {f"{stem}y{rest}"}
            else:
                usual = f"ko {rest}" if column == "as" else f"kA {rest}"
        elif h in "cCwWtT":
            usual = stem + {"c": "S", "C": "S", "w": "z", "W": "z"}.get(h, "s") + rest
        else:
            usual = f"{word} {rest}"
            if h in "Szs":
                variants = {stem + h + rest}
        check(word, rest, usual, variants)


# ---------------------------------------------------------------- section 5: stops and nasals

STOPS = {"k": "gNG", "w": "qRQ", "t": "dnD", "p": "bmB"}


@pytest.mark.parametrize("final", STOPS)
def test_stops(final):
    soft, nasal, breathed = STOPS[final]
    for h in VOWELS + "gGdDbByrvljJqQnmhScCwWskKpPtTz":
        rest = h + ("k" if h in VOWELS else "ata")
        variants = set()
        if h in "nm":
            usual, variants = f"va{nasal}{rest}", {f"va{soft}{rest}"}
        elif h == "h":
            usual, variants = f"va{soft}{breathed}ata", {f"va{soft}{rest}"}
        elif h == "S":
            usual, variants = ("vacCata", {"vacSata"}) if final == "t" else (f"va{final}Sata", {f"va{final}Cata"})
        elif h in VOWELS + "gGdDbByrvljJqQ":
            usual = "va" + ({"l": "l", "j": "j", "J": "j", "q": "q", "Q": "q"}.get(h, soft) if final == "t" else soft) + rest
        else:
            usual = "va" + ({"c": "c", "C": "c", "w": "w", "W": "w"}.get(h, final) if final == "t" else final) + rest
            if final == "w" and h == "s":
                variants = {"vawtsata"}
        check("va" + final, rest, usual, variants)


@pytest.mark.parametrize("before", ["ta", "tA"])
def test_nasals(before):
    class_nasal = {**dict.fromkeys("kKgG", "N"), **dict.fromkeys("cCjJ", "Y"), **dict.fromkeys("wWqQ", "R"), **dict.fromkeys("tTdDn", "n"), **dict.fromkeys("pPbBm", "m")}
    for h in VOWELS + "kKgGcCjJwWqQtTdDnpPbBmyvrlSzsh":
        rest = h + ("k" if h in VOWELS else "ata")
        if h in VOWELS:
            for nasal in "nNm":
                check(before + nasal, rest, before + nasal * (2 if before == "ta" and nasal != "m" else 1) + rest)
            continue
        # -n
        special = {"c": "MS", "C": "MS", "w": "Mz", "W": "Mz", "t": "Ms", "T": "Ms", "j": "Y", "J": "Y", "q": "R", "Q": "R", "l": "l~"}
        if h == "S":
            check(before + "n", rest, before + "YCata", {before + x for x in ("YSata", "YcSata", "YcCata")})
        elif h in special and special[h][0] == "M":                  # 8.3.2: the vowel may be nasalised instead
            check(before + "n", rest, before + special[h] + rest, {before + "~" + special[h][1] + rest})
        else:
            others = {"s": {before + "nt" + rest}, "l": {before + "Ml" + rest}}          # imAMllokAn: so printed in DCS texts
            check(before + "n", rest, before + special.get(h, "n") + rest, others.get(h, ()))
        # -m
        variant = {before + class_nasal[h] + rest} if h in class_nasal else {before + h + "~" + rest} if h in "yvl" else set()
        check(before + "m", rest, before + "M " + rest, variant)
        # -N; the notes give k before all three sibilants
        check(before + "N", rest, before + "N" + rest, {before + "Nk" + rest} if h in "Szs" else ())

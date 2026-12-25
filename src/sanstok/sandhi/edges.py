"""Sandhi between two edges of sound: the part that needs no word list.

`edits` looks at the last two sounds of one word and the first two of the next and returns every permitted
change, the usual one first. Tables and defaults: notes 02 sections 3-5 and 7. Spaces follow common print (notes 01
section 5, convention B): a space stays only after a vowel, anusvara or visarga.
"""

from __future__ import annotations

from functools import lru_cache

from ..text.sounds import (
    GLIDE, GUNA, LENGTHEN, NASALS, SEMIVOWELS, SHORT, SHORTEN, SIBILANTS, STOPS, VOICED_CONSONANTS, VOICELESS, VOWELS,
    VRDDHI, aspirated, nasal_of, voiced, voiceless,
)
from .shapes import NONE, Edit, Flags

UNCHANGED = Edit(0, "", 0, ())


@lru_cache(maxsize=None)
def edits(tail: str, head: str, context: str = "sentence", flags: Flags = NONE) -> tuple[Edit, ...]:
    """All permitted joins of ...tail + head... The words must be in pause form (see `pausa`)."""
    last, first = tail[-1], head[0]
    gap = " " if context == "sentence" else ""
    if last in VOWELS:
        if first in VOWELS:
            if _stays_apart(last, flags):
                return (Edit(0, " ", 0, ("1.1.11" if "dual" in flags else "1.1.14" if len(tail) == 1 else "1.1.15", "6.1.125")),)
            return tuple(_vowels(last, first, context, gap))
        if first == "C":
            doubled = Edit(0, "c", 0, ("6.1.73" if last in SHORT else "6.1.76", "8.4.40"))
            plain = Edit(0, gap, 0, ())
            if last in SHORT or context == "prefix":
                return (doubled,)
            return (plain, doubled) if context == "sentence" else (doubled, plain)
        return (Edit(0, gap, 0, ()),)
    if last == "H":
        return tuple(_visarga(tail[-2:-1], head, context, gap, "r_final" in flags))
    if last == "m":
        return tuple(_final_m(head, context, gap))
    if last in "nNR":
        if context == "compound" and last == "n" and tail[-2:-1] in ("a", "i"):
            return _stem_in_n(tail[-2:-1], head)
        return tuple(_final_nasal(tail[-2:-1], last, head))
    if last in "kwtp":
        return tuple(_final_stop(last, head))
    return (UNCHANGED,)


def _stays_apart(last: str, flags: Flags) -> bool:
    return ("dual" in flags and last in "IUe") or "particle" in flags


def _vowels(x: str, y: str, context: str, gap: str) -> list[Edit]:
    if x in "aA":
        if context == "prefix" and y == "f":
            return [Edit(1, "Ar", 1, ("6.1.91", "1.1.51"))]
        if context == "prefix" and y in "eo":
            return [Edit(1, "", 0, ("6.1.94",))]
        if y in "aA":
            return [Edit(1, "A", 1, ("6.1.101",))]
        if y in "eEoO":
            return [Edit(1, VRDDHI[y], 1, ("6.1.88",))]
        out = [Edit(1, GUNA[y], 1, ("6.1.87", "1.1.51") if y in "fFxX" else ("6.1.87",))]
        if y == "f" and context != "prefix":
            out.append(_hiatus(x, gap, "6.1.128"))
        return out
    if x in GLIDE:
        if LENGTHEN[x] == LENGTHEN.get(y):
            out = [Edit(1, LENGTHEN[x], 1, ("6.1.101",))]
            if x in "fF" and y == "f":
                out.append(Edit(1, "f", 1, ("6.1.101",)))
        else:
            out = [Edit(1, GLIDE[x], 0, ("6.1.77",))]
        if y == "f" and context != "prefix":
            out.append(_hiatus(x, gap, "6.1.128"))
        elif context == "sentence" and LENGTHEN[x] != LENGTHEN.get(y):
            out.append(_hiatus(x, gap, "6.1.127"))
        return out
    if x in "eo" and y == "a":
        return [Edit(0, "'", 1, ("6.1.109",))]
    base, glide = {"e": "ay", "o": "av", "E": "Ay", "O": "Av"}[x]
    dropped = Edit(1, base + gap, 0, ("6.1.78", "8.3.19"))
    kept = Edit(1, base + glide, 0, ("6.1.78",))
    return [dropped, kept] if context == "sentence" and x != "O" else [kept, dropped]


def _hiatus(x: str, gap: str, rule: str) -> Edit:
    """The vowels stay side by side, the first one short: cakri atra, sapta fzi."""
    return Edit(1, SHORTEN[x] + gap, 0, (rule,)) if x in SHORTEN else Edit(0, gap, 0, (rule,))


def _visarga(vowel: str, head: str, context: str, gap: str, r_final: bool) -> list[Edit]:
    y, y2 = head[0], head[1:2]
    if y in VOICELESS:
        return _visarga_voiceless(vowel, y, y2, context, gap)
    if vowel in ("a", "A") and not r_final:
        if y in VOICED_CONSONANTS:
            if vowel == "a":
                return [Edit(2, "o" + gap, 0, ("8.2.66", "6.1.114", "6.1.87"))]
            return [Edit(1, gap, 0, ("8.2.66", "8.3.17", "8.3.22"))]
        if vowel == "a" and y == "a":
            return [Edit(2, "o'", 1, ("8.2.66", "6.1.113", "6.1.87", "6.1.109"))]
        return [Edit(1, gap, 0, ("8.2.66", "8.3.17", "8.3.19")), Edit(1, "y", 0, ("8.2.66", "8.3.17"))]
    rules = ("8.3.14",) if r_final else ("8.2.66", "8.3.14")
    if y == "r":
        if vowel in ("a", "i", "u"):
            return [Edit(2, LENGTHEN[vowel] + gap, 0, (*rules, "6.3.111"))]
        return [Edit(1, gap, 0, rules)]
    return [Edit(1, "r", 0, () if r_final else ("8.2.66",))]


def _visarga_voiceless(vowel: str, y: str, y2: str, context: str, gap: str) -> list[Edit]:
    kept = Edit(0, gap, 0, ("8.3.15",))
    if y in SIBILANTS:
        out = [Edit(0, gap, 0, ("8.3.15", "8.3.36")), Edit(1, y, 0, ("8.3.15", "8.3.34", "8.3.36"))]
        if y2 and y2 in VOICELESS:
            out.append(Edit(1, gap, 0, ("8.3.15", "8.3.36")))
        return out
    if y2 and y2 in SIBILANTS:
        return [Edit(0, gap, 0, ("8.3.15", "8.3.35"))]
    if y in "cC":
        return [Edit(1, "S", 0, ("8.3.15", "8.3.34", "8.4.40"))]
    if y in "wW":
        return [Edit(1, "z", 0, ("8.3.15", "8.3.34", "8.4.41"))]
    if y in "tT":
        return [Edit(1, "s", 0, ("8.3.15", "8.3.34"))]
    if context != "sentence" and vowel in ("i", "u"):
        return [Edit(1, "z", 0, ("8.3.15", "8.3.45" if context == "compound" else "8.3.41"))]
    return [kept._replace(rules=("8.3.15", "8.3.37"))]


def _final_m(head: str, context: str, gap: str) -> list[Edit]:
    y, y2 = head[0], head[1:2]
    if y in VOWELS:
        return [UNCHANGED]
    dot = Edit(1, "M" + gap, 0, ("8.3.23",))
    if y in STOPS or y in NASALS:
        nasal = Edit(1, nasal_of(y), 0, ("8.3.23", "8.4.59"))
        return [dot, nasal] if context == "sentence" else [nasal, dot]
    if y in "ylv":
        return [dot, Edit(1, y + "~", 0, ("8.3.23", "8.4.59"))]
    if y == "h" and y2:
        if y2 == "m":
            return [dot, Edit(0, "", 0, ("8.3.26",))]
        if y2 == "n":
            return [dot, Edit(1, "n", 0, ("8.3.27",))]
        if y2 in "yvl":
            return [dot, Edit(1, y2 + "~", 0, ("8.3.26",))]
    return [dot]


def _stem_in_n(vowel: str, head: str) -> tuple[Edit, ...]:
    """rAjan + puruza: a stem gives up its n, and what is left joins again (8.2.7)."""
    return tuple(
        Edit(e.drop_a + 1, e.mid, e.drop_b, ("8.2.7", *e.rules)) for e in edits(vowel, head, "compound") if "6.1.128" not in e.rules
    )


def _becomes_ch(y2: str) -> bool:
    """S turns to C only before a vowel, semivowel, h or nasal (8.4.63 with varttika)."""
    return bool(y2) and (y2 in VOWELS or y2 in SEMIVOWELS or y2 in NASALS or y2 == "h")


def _final_nasal(before: str, x: str, head: str) -> list[Edit]:
    y, y2 = head[0], head[1:2]
    if y in VOWELS:
        return [Edit(0, x, 0, ("8.3.32",))] if before and before in SHORT else [UNCHANGED]
    if x != "n":
        out = [UNCHANGED]
        if y in SIBILANTS:
            out.append(Edit(0, "k" if x == "N" else "w", 0, ("8.3.28",)))
        return out
    if y in "cCwWtT" and not (y2 and y2 in SIBILANTS):
        sibilant, last = {"c": ("S", ("8.4.40",)), "w": ("z", ("8.4.41",)), "t": ("s", ())}[voiceless(y)]
        rules = ("8.3.7", "8.3.4", "8.3.15", "8.3.34", *last)
        return [Edit(1, "M" + sibilant, 0, rules), Edit(1, "~" + sibilant, 0, ("8.3.7", "8.3.2", "8.3.15", "8.3.34", *last))]
    if y == "S":
        plain, inserted = Edit(1, "Y", 0, ("8.4.40",)), Edit(1, "Yc", 0, ("8.3.31", "8.4.40"))
        if not _becomes_ch(y2):
            return [plain, inserted]
        return [Edit(1, "YC", 1, ("8.3.31", "8.4.40", "8.4.63", "8.4.65")), plain, inserted, Edit(1, "YcC", 1, ("8.3.31", "8.4.40", "8.4.63"))]
    if y in "jJ":
        return [Edit(1, "Y", 0, ("8.4.40",))]
    if y in "qQ":
        return [Edit(1, "R", 0, ("8.4.41",))]
    if y == "l":
        return [Edit(1, "l~", 0, ("8.4.60",)), Edit(1, "Ml", 0, ("8.4.60",))]      # the second is how many books print it
    if y == "s":
        return [UNCHANGED, Edit(0, "t", 0, ("8.3.30",))]
    return [UNCHANGED]


def _final_stop(x: str, head: str) -> list[Edit]:
    y, y2 = head[0], head[1:2]
    soft = Edit(1, voiced(x), 0, ("8.2.39",))
    if y in VOWELS:
        return [soft]
    if y in NASALS:
        return [Edit(1, nasal_of(x), 0, ("8.2.39", "8.4.45")), soft]
    if y == "h":
        return [Edit(1, voiced(x) + aspirated(voiced(x)), 1, ("8.2.39", "8.4.62")), soft]
    if x == "t":
        if y in "cC":
            return [Edit(1, "c", 0, ("8.4.40", "8.4.55"))]
        if y in "jJ":
            return [Edit(1, "j", 0, ("8.2.39", "8.4.40"))]
        if y in "wW":
            return [Edit(1, "w", 0, ("8.4.41", "8.4.55"))]
        if y in "qQ":
            return [Edit(1, "q", 0, ("8.2.39", "8.4.41"))]
        if y == "l":
            return [Edit(1, "l", 0, ("8.4.60",))]
        if y == "S":
            plain = Edit(1, "c", 0, ("8.4.40", "8.4.55"))
            return [Edit(1, "cC", 1, ("8.4.40", "8.4.55", "8.4.63")), plain] if _becomes_ch(y2) else [plain]
    if y in VOICELESS:
        out = [UNCHANGED]
        if y == "S" and _becomes_ch(y2):
            out.append(Edit(0, "C", 1, ("8.4.63",)))
        if y == "s" and x == "w":
            out.append(Edit(0, "t", 0, ("8.3.29",)))
        return out
    return [soft]


def with_plain_n(word: str) -> list[str]:
    """The word with n back in place of R, one R (or RR) at a time."""
    out = []
    for k, c in enumerate(word):
        if c == "R" and word[k - 1 : k] != "R":
            pair = word[k + 1 : k + 2] == "R"
            out.append(word[:k] + ("nn" if pair else "n") + word[k + 1 + pair :])
    return out

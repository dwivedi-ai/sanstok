"""Joining two words: the sound rules of `edges` plus the words and prefixes that have rules of their own."""

from __future__ import annotations

import re
from collections.abc import Collection
from functools import lru_cache

from ..text.sounds import CONSONANTS, LETTERS, STOPS, VOWELS, VOICELESS, NASALS, SEMIVOWELS
from . import lists as L
from .edges import UNCHANGED, edits
from .pausal import pausa
from .shapes import NONE, Context, Edit, Flags, Joined

_LEFT_ALONE = L.ADAS_DUALS | L.VOWEL_PARTICLES | L.O_PARTICLES
_SENTENCE_LEFT = _LEFT_ALONE | L.BHO | L.SAH | L.EVA_E | L.TIMES | L.IS_US | L.R_FINAL | L.R_OR_S | {"praSAn", "kimu", "mA", "A", "kAn", "nFn"}
_SENTENCE_RIGHT = ("om", "oM", "iti", "iva")


def join(
    a: str,
    b: str,
    *,
    a_flags: Collection[str] = NONE,
    b_flags: Collection[str] = NONE,
    context: Context = "sentence",
) -> list[Joined]:
    """Join two words. Every permitted result, the usual one first, each with its rules.

    sentence   two words of a sentence; `a` in pause form (or with its real final s, r, d ...: it is reduced first)
    compound   member + member; `a` is a bare stem (rAjan, manas, vAc), and there is never a space
    prefix     verb prefix + verb form or verbal noun; a word that is no prefix is joined as a compound member
    inside     stem or root + ending; internal rules, no words are formed (vAc + ya = vAcya)

    Flags are explained in `shapes`. In the text a space means the words stay apart in common print.
    """
    if not a or not b:
        return [Joined(a + b, (), len(a))]
    if context == "inside":
        from .inner import join_inside
        return join_inside(a, b)
    first, flags = prepare(a, frozenset(a_flags))
    if b[0] not in LETTERS or b[0] == "'" or first[-1] not in LETTERS:
        return [Joined(f"{a} {b}", (), len(a))]
    out: dict[str, Joined] = {}
    for e in all_edits(first, b, context, flags, frozenset(b_flags)):
        at = len(first) - e.drop_a
        text = first[:at] + e.mid + b[e.drop_b :]
        out.setdefault(text, Joined(text, e.rules, at))
    return list(out.values())


def prepare(a: str, flags: Flags = NONE) -> tuple[str, Flags]:
    """The first word in pause form, with r_final set when its letters or the word list show an original r."""
    if a[-1] == "r":
        flags |= {"r_final"}
    a = pausa(a)
    if a in L.R_FINAL:
        flags |= {"r_final"}
    if a not in L.SAH:
        flags -= {"sah"}
    if a[-1] != "H":
        flags -= {"r_final"}
    if "particle" in flags and not (len(a) == 1 or a[-1] == "o") or "dual" in flags and a[-1] not in "IUe":
        flags -= {"particle", "dual"}
    return a, flags


def is_special(a: str, b: str, context: Context, b_flags: Flags = NONE) -> bool:
    """Whether word lists have a say in this join; otherwise `edits` alone decides."""
    if b_flags:
        return True
    if context == "sentence":
        return a in _SENTENCE_LEFT or b.startswith(_SENTENCE_RIGHT)
    if context == "prefix":
        return True
    return a in _COMPOUND_LEFT or b.startswith(_COMPOUND_RIGHT) or _may_retroflex(a, b)


def all_edits(a: str, b: str, context: Context, flags: Flags, b_flags: Flags = NONE) -> list[Edit]:
    """Every permitted change for two prepared words."""
    if context == "prefix":
        from .prefixes import is_prefix, prefix_edits
        if is_prefix(a):
            return prefix_edits(a, b, b_flags)
        context = "compound"
    ordinary = list(edits(a[-2:], b[:2], context, flags))
    if not is_special(a, b, context, b_flags):
        return ordinary
    if "has_A" in b_flags and a[-1] in "aA" and b[0] in VOWELS:
        return [Edit(1, "", 0, ("6.1.95",))]
    if context == "sentence":
        return _sentence_words(a, b, flags, ordinary)
    return _compound_words(a, b, flags, ordinary)


# ------------------------------------------------------------------ between the words of a sentence

def _sentence_words(a: str, b: str, flags: Flags, ordinary: list[Edit]) -> list[Edit]:
    first = b[0]
    vowel = first in VOWELS
    if vowel and a in L.ADAS_DUALS:
        return [Edit(0, " ", 0, ("1.1.12", "6.1.125"))]
    if vowel and (a in L.VOWEL_PARTICLES or a in L.O_PARTICLES):
        apart = [Edit(0, " ", 0, ("1.1.14" if len(a) == 1 else "1.1.15", "6.1.125"))]
        if a == "u" and b == "iti":
            apart += [Edit(1, "v", 0, ("1.1.17", "6.1.77")), Edit(1, "U~ ", 0, ("1.1.18",))]
        return apart
    if a == "kimu" and vowel:
        return [Edit(0, " ", 0, ("1.1.14", "6.1.125")), Edit(1, "v", 0, ("8.3.33",))]
    if a in L.SAH:
        if first in CONSONANTS:
            return [Edit(1, " ", 0, ("6.1.132",))]
        if a == "saH" and first != "a":                              # sEza, for the metre
            return ordinary + [e._replace(drop_a=2, rules=("6.1.134", *e.rules)) for e in edits("a", b[:2], "sentence")[:1]]
        return ordinary
    if a in L.BHO and first not in VOICELESS:
        out = [Edit(1, " ", 0, ("8.3.17", "8.3.20" if vowel else "8.3.22"))]
        return out + [Edit(1, "y", 0, ("8.3.17",))] if vowel else out
    if a in L.R_OR_S and "r_final" not in flags:
        return ordinary + [e for e in edits(a[-2:], b[:2], "sentence", frozenset({"r_final"})) if e not in ordinary]
    if a == "ahaH" and b.startswith(L.AHAN_O):
        return [Edit(2, "o ", 0, ("8.2.68", "6.1.114", "6.1.87"))]
    if a in L.TIMES | L.IS_US and first in "kKpP" and len(ordinary) == 1 and b[1:2] not in tuple("Szs"):
        return ordinary + [Edit(1, "z", 0, ("8.3.43" if a in L.TIMES else "8.3.44",))]
    if a == "praSAn" and first in "cCwWtT":
        return [UNCHANGED]
    if a in ("mA", "A") and first == "C":
        return [Edit(0, "c", 0, ("6.1.74", "8.4.40"))]
    if a == "kAn" and b == "kAn":
        return [Edit(1, "Ms", 0, ("8.3.12", "8.3.4"))]
    if a == "nFn" and first == "p":
        return ordinary + [Edit(1, "MH ", 0, ("8.3.10", "8.3.4"))]
    if b in ("om", "oM") and a[-1] in "aA":
        return [Edit(1, "", 0, ("6.1.95",))]
    if a in L.EVA_E and b == "eva":
        return ordinary + [Edit(1, "", 0, ("6.1.94",))]
    if b == "iti" and a[-1] == "o" and "particle" not in flags:
        return ordinary + [Edit(0, " ", 0, ("1.1.16", "6.1.125"))]
    if b == "iva" and "dual" in flags:                               # maRIva: the Kashika allows it, later teachers do not
        return ordinary + [e for e in edits(a[-2:], b[:2], "sentence") if "6.1.127" not in e.rules]
    return ordinary


# ------------------------------------------------------------------ inside compounds

_COMPOUND_LEFT = frozenset(
    {a for a, _ in L.COMPOUND_PAIRS} | L.FTA_RNA | L.PADA_KEEPS_S | L.VANA_ALWAYS | L.VANA_EITHER | L.AHAN | L.R_BEFORE_PATI
    | L.R_FINAL | L.R_OR_S | {"a", "an", "go", "catuH", "muhuH", "namaH", "puraH", "tiraH", "pum", "puMs", "sam", "zaw", "ut"}
)
_COMPOUND_RIGHT = tuple({*L.KEEPS_S, *L.SUFFIXES_KEEP_S, "fta", "fRa", "otu", "ozW", "ahn", "pAna"})
_ENDING_N = re.compile(r"(?:e|A|I|U|i)n(?=(?:a|A|Am|i|aH|am|O|e|os|oH|I|A?H|yaH|yO|yA|yAH|yE|Iz?u?)$)|(?<=ha)n(?=(?:A|am|aH|O|e|i|oH|Am)$)")
_TRANSPARENT = frozenset(VOWELS + "hyvr" + "kKgGN" + "pPbBm" + "M")


def _compound_words(a: str, b: str, flags: Flags, ordinary: list[Edit]) -> list[Edit]:
    first = b[0]
    for (left, start), (whole, rule) in _PAIRS_BY_LEFT.get(a, ()):
        if b.startswith(start):
            special = Edit(*_difference(a, start, whole), (rule,))
            return [special, *ordinary] if (left, start) in L.ALSO_ORDINARY else [special]
    if a in ("a", "an"):
        if first in VOWELS:                                          # an-aSva (6.3.73-74)
            return [Edit(0, "n", 0, ("6.3.73", "6.3.74")) if a == "a" else UNCHANGED]
        return ordinary
    if a == "go" and first in VOWELS:
        spread = [Edit(e.drop_a, "av" + e.mid, e.drop_b, ("6.1.123", *e.rules)) for e in edits("a", b[:2], "compound")[:1]]
        return spread + ordinary + ([Edit(0, "", 0, ("6.1.122",))] if first == "a" else [])
    if a in L.AHAN:
        if b.startswith(L.AHAN_O):
            return [Edit(2, "o", 0, ("8.2.68", "6.1.114", "6.1.87"))]
        ordinary = list(edits("aH", b[:2], "compound", frozenset({"r_final"})))
        if a == "ahan":
            ordinary = [e._replace(mid=e.mid if e.drop_a else "H" + e.mid, drop_a=e.drop_a or 1, rules=("8.2.69", *e.rules)) for e in ordinary]
    if a in L.R_BEFORE_PATI | {"ahan"} and b.startswith("pat"):
        return [Edit(1, "r", 0, ("8.2.70",)), *ordinary]
    if a in L.R_OR_S and "r_final" not in flags:
        return list(dict.fromkeys(ordinary + list(edits(a[-2:], b[:2], "compound", frozenset({"r_final"})))))
    if a[-1] == "H" and first in "kKpP" and b[1:2] not in tuple("Szs"):
        return _keeps_s(a, b, ordinary)
    if a[-1] in "aA" and b.startswith(("fta", "fRa")):
        if b.startswith("fRa"):
            return [Edit(1, "Ar", 1, ("6.1.89",))] if a in L.FTA_RNA else ordinary
        return [Edit(1, "Ar", 1, ("6.1.89",)), *ordinary]            # suKArta "struck by joy", but paramarta
    if a[-1] in "aA" and b.startswith(("otu", "ozW")):
        return [Edit(1, "", 0, ("6.1.94",)), *ordinary]              # bimbozWa or bimbOzWa
    if a in ("pum", "puMs") and first in VOICELESS and first in STOPS and (b[1:2] in tuple(VOWELS + SEMIVOWELS + NASALS)):
        sibilant = {"c": "S", "C": "S", "w": "z", "W": "z"}.get(first, "s")
        return [Edit(1 if a == "pum" else 2, "M" + sibilant, 0, ("8.3.6", "8.3.4"))]
    if a == "sam":
        return _sam(b, ordinary)
    if a == "ut" and b.startswith(("sTA", "sTi", "stam", "staB")):
        return [Edit(0, "", 1, ("8.4.61",))]
    if a == "zaw" and b.startswith(("navati", "nagar")):
        return [Edit(1, "RR", 1, ("8.4.42", "8.4.41", "8.4.45"))]
    return _compound_n(a, b, ordinary)


def _keeps_s(a: str, b: str, ordinary: list[Edit]) -> list[Edit]:
    """Where a compound keeps s or z before k and p, instead of visarga."""
    kept = Edit(0, "", 0, ("8.3.15", "8.3.37"))
    if a == "muhuH":
        return [kept]                                                # 8.3.41 with varttika
    if a == "catuH":
        return [Edit(1, "z", 0, ("8.3.41",)), kept]
    if a[-2:-1] != "a":
        return ordinary
    s = Edit(1, "s", 0, ("8.3.46",))
    if a in ("namaH", "puraH", "tiraH") and b.startswith(L.KR):
        return [s._replace(rules=("8.3.42",)), kept] if a == "tiraH" else [s._replace(rules=("8.3.40",))]
    if a in L.PADA_KEEPS_S and b.startswith("pad"):
        return [s._replace(rules=("8.3.47",))]
    if a not in L.INDECLINABLE_H:
        if b in L.SUFFIXES_KEEP_S:
            return [s._replace(rules=("8.3.38",))]
        if b.startswith(L.KEEPS_S):
            return [s]
    return ordinary


def _sam(b: str, ordinary: list[Edit]) -> list[Edit]:
    if b.startswith("rAj") or b.startswith("rAw"):
        return [UNCHANGED._replace(rules=("8.3.25",))]
    if b.startswith(L.KR) and not b.startswith("kara") or b.startswith(("karaR", "karo")):
        rules = ("6.1.137", "8.3.5")
        return [Edit(1, "Ms", 0, rules), Edit(1, "Mss", 0, rules), Edit(1, "~s", 0, rules), Edit(1, "~ss", 0, rules)]
    return ordinary


def _compound_n(a: str, b: str, ordinary: list[Edit]) -> list[Edit]:
    """n of the second member after r, z or f of the first (8.4.3-13)."""
    if not trigger_open(a):
        return ordinary
    if b.startswith("ahn"):
        return [with_n(e, b, 2, "8.4.7") for e in ordinary] if a[-1] in "a" else ordinary
    if b.startswith("van") and b[3:4] in tuple("aeAI"):
        turned = [with_n(e, b, 2, "8.4.5") for e in ordinary]
        return turned if a in L.VANA_ALWAYS else ordinary + turned if a in L.VANA_EITHER else ordinary
    if b.startswith("pAn"):
        return ordinary + [with_n(e, b, 2, "8.4.10") for e in ordinary]
    match = None
    for match in _ENDING_N.finditer(b):
        pass
    if match is None:
        return ordinary
    place = match.end() - 1
    if not all(c in _TRANSPARENT for c in b[:place]):
        return ordinary
    turned = [with_n(e, b, place, "8.4.11") for e in ordinary]
    if any(c in "kKgGN" for c in b):
        return [e._replace(rules=(*e.rules[:-1], "8.4.13")) for e in turned]
    if sum(c in VOWELS for c in b) == sum(c in VOWELS for c in b[place + 1 :]) + 1 and b.startswith(("han", "p")):
        return [e._replace(rules=(*e.rules[:-1], "8.4.12")) for e in turned]
    return ordinary + turned


def _may_retroflex(a: str, b: str) -> bool:
    return "n" in b and trigger_open(a)


@lru_cache(maxsize=65536)
def trigger_open(a: str) -> bool:
    """Whether an r, z or f of `a` can still reach an n after it: nothing in between blocks (8.4.1-2)."""
    for c in reversed(a):
        if c in "rzfF":
            return True
        if c not in _TRANSPARENT and c not in "H":
            return False
    return False


def with_n(e: Edit, b: str, place: int, rule: str) -> Edit:
    """The same join with b[place], an n, turned into R (and a following n too: niRRa)."""
    end = place + 1
    turned = "R"
    if b[end : end + 1] == "n":
        end, turned = end + 1, "RR"
    if e.drop_b > place:
        return e
    return Edit(e.drop_a, e.mid + b[e.drop_b : place] + turned, end, (*e.rules, rule))


def _difference(a: str, start: str, whole: str) -> tuple[int, str, int]:
    """How a + start became `whole`, as an edit."""
    same = 0
    while same < min(len(a), len(whole)) and a[same] == whole[same]:
        same += 1
    tail = 0
    while tail < min(len(start), len(whole) - same) and start[-1 - tail] == whole[-1 - tail]:
        tail += 1
    return len(a) - same, whole[same : len(whole) - tail], len(start) - tail


_PAIRS_BY_LEFT: dict[str, list] = {}
for _pair, _result in L.COMPOUND_PAIRS.items():
    _PAIRS_BY_LEFT.setdefault(_pair[0], []).append((_pair, _result))

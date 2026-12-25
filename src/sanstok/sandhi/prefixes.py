"""Verb prefix + verb form or verbal noun: upa + eti = upEti, ni + sIdati = nizIdati, pra + namati = praRamati.

The rules depend on the root, which this module knows only by the first letters of its forms (`lists`). Where those
letters leave two roots possible, both results are given.
"""

from __future__ import annotations

import re
from functools import lru_cache

from ..text.sounds import VOWELS
from . import lists as L
from .edges import edits
from .shapes import Edit, Flags

_R_FINAL: Flags = frozenset({"r_final"})
_ENDING_R = frozenset({"niH", "duH", "antaH"})
_IU = tuple("iu")
_CHAIN_STARTS = ("sam", "anu", "prati", "aBi", "vi", "upa", "pra", "pari", "A")
# Endings that may follow the n of -ana, -mAna, -anIya, -in (8.4.29) and of case endings in n.
_AFTER_N = ("(?:Iy)?(?:a|A|i|I|aH|aM|am|AH|AM|Am|O|e|E|asya|Aya|At|ayoH|ezu|AByAm|"
            "eByaH|AByaH|AByaM|ayA|AyE|AyAH|AyAm|Asu|aka|oH|iH|IH|im|Im|yA|yE|yAH|yAm|O|AnAm|AnAM|ena)$")
_KRT_N = re.compile(rf"(?<=[aAiIuU])n(?={_AFTER_N})")
_ROOT_N = ("nam", "nat", "nay", "nI", "nin", "net", "nez", "nah", "nadd", "nad", "nAd", "nud", "nod", "nunn", "nut", "nij", "nej", "nekt",
           "nav", "nuv", "nu", "naS", "nAS", "neS", "nyub")                                 # their n is written R in the root list (6.1.65)
_AY = ("ayat", "ayant", "aye", "ayAv", "ayAm", "ayasv", "ayaD", "ayit", "ayiz", "Ayat", "Ayant", "Aye")   # ay "go", middle voice
_LOOSE_AFTER_A = ("sIv", "sah", "sk", "stO", "sto", "stav", "stu", "svaj", "svaY", "svaN")   # paryazwOt, paryastOt (8.3.71)
_SAMA = re.compile(r"sama(?:H|m|M|sya|tA|tva.*|yoH|yA)?$|sam(?:A|AH|Am|O|e|eRa|ena|E|ezu|At|Aya|Ani|AnAm)$")


@lru_cache(maxsize=1)
def _chains() -> dict[str, tuple[str, ...]]:
    """Every prefix, and every usual row of two or three: vyA = vi + A, samupa = sam + upa."""
    single = {p: (p,) for p in (*L.PREFIXES, *L.GATI)}
    double = {_plain(p, q): (p, q) for p in L.PREFIXES for q in L.PREFIXES if p != q}
    triple = {_plain(p, joined): (p, *parts) for p in _CHAIN_STARTS for joined, parts in double.items() if p not in parts}
    return {**triple, **double, **single}


def _plain(a: str, b: str) -> str:
    e = edits(a[-2:], b[:2], "prefix", _R_FINAL if a in _ENDING_R else frozenset())[0]
    return a[: len(a) - e.drop_a] + e.mid + b[e.drop_b :]


def is_prefix(a: str) -> bool:
    return a in _chains()


def prefix_edits(a: str, b: str, b_flags: Flags) -> list[Edit]:
    last = _chains()[a][-1]
    whole = _whole(a, last, b)
    if whole:
        return whole
    if "has_A" in b_flags and a[-1] in "aA" and b[0] in VOWELS:
        out = [Edit(1, "", 0, ("6.1.95",))]
    else:
        out = list(edits(a[-2:], b[:2], "prefix", _R_FINAL if last in _ENDING_R else frozenset()))
        if last in ("namaH", "puraH", "tiraH") and b.startswith(L.KR):
            s = Edit(1, "s", 0, ("8.3.42" if last == "tiraH" else "8.3.40",))
            out = [s] if last == "puraH" else [s, *out]                      # namaH as a prefix word is optional with kf (1.4.74)
    out = [new for e in out for new in _turn_s(last, b, e)]
    return list(dict.fromkeys(new for e in out for new in _turn_n(a, last, b, e)))


def _whole(a: str, last: str, b: str) -> list[Edit] | None:
    """Joins that replace the ordinary one altogether."""
    if last == "sam":
        from .joining import _sam
        special = _sam(b, [])
        return special or None
    if last == "ut" and b.startswith(("sTA", "sTi", "sTI", "stamB", "staB")):
        return [Edit(0, "", 1, ("8.4.61",))]
    if last in ("pra", "parA", "upa", "ava", "apa", "A") and b.startswith(L.ETI):
        return [Edit(1, "E", 1, ("6.1.89",))]
    if last == "pra" and b.startswith("UQ"):
        return [Edit(1, "O", 1, ("6.1.89",))]
    if last == "pra" and b in L.PRA_VRDDHI_WORDS:
        return [Edit(1, "O" if b[0] == "U" else "E", 1, ("6.1.89",))]
    if last in ("pra", "parA") and b.startswith(_AY):
        moved = Edit(2, "lA", 1, ("6.1.101", "8.2.19"))
        return [moved, Edit(1, "A", 1, ("6.1.101",))]
    if last in ("upa", "pari") and b.startswith(L.KR):
        plain = Edit(0, "", 0, ())
        extra = Edit(0, "s" if last == "upa" else "z", 0, ("6.1.139",) if last == "upa" else ("6.1.137", "8.3.70"))
        return [plain, extra]
    return None


# ------------------------------------------------------------------ s becomes z

def _turn_s(last: str, b: str, e: Edit) -> list[Edit]:
    """nizIdati, aByaziYcat, aBitazWO (8.3.63-70)."""
    if not (last.endswith(_IU) or last in ("niH", "duH")) or e.drop_b:
        return [e]
    for at in (0, 1, 2):
        if b[at : at + 1] != "s" or (at == 1 and b[0] != "a") or (at == 2 and not b.startswith("tasT")):
            continue
        rule, optional = _s_rule(last, b[at:], at)
        if rule is None:
            return [e]
        turned = _with_z(b, at)
        same = _common_tail(b, turned)
        out = Edit(e.drop_a, e.mid + turned[: len(turned) - same], len(b) - same, (*e.rules, *(("8.3.63",) if at == 1 else ("8.3.64",) if at else ()), rule))
        return [e, out] if last == "su" else [out, e] if optional else [out]
    return [e]


def _s_rule(last: str, root: str, at: int) -> tuple[str | None, bool]:
    if at == 0 and last in ("su", "vi", "niH", "duH") and (_SAMA.match(root) or root.startswith("supt")):
        return "8.3.88", False
    if last in ("niH", "duH") or any(last == p and root.startswith(start) for p, start in L.S_UNCHANGED):
        return None, False
    if root.startswith(L.S_OPTIONAL):
        return ("8.3.72", True) if root.startswith("syand") and last in ("anu", "vi", "pari", "aBi", "ni") else (None, False)
    for start, prefixes, rule in L.S_ROOTS:
        if root.startswith(start) and (prefixes is None or last in prefixes):
            return rule, at == 1 and last in ("pari", "ni", "vi") and root.startswith(_LOOSE_AFTER_A)
    return None, False


def _with_z(b: str, at: int) -> str:
    """b with its s turned, and the t T n that follow turned with it: sTA -> zWA, sanna -> zaRRa."""
    from .inner import retroflex
    tail = b[at + 1 :]
    tail = {"t": "w", "T": "W", "n": "R"}.get(tail[:1], tail[:1]) + tail[1:]
    return b[:at] + retroflex("z" + tail)


def _common_tail(x: str, y: str) -> int:
    n = 0
    while n < min(len(x), len(y)) and x[-1 - n] == y[-1 - n]:
        n += 1
    return n


# ------------------------------------------------------------------ n becomes R

def _turn_n(a: str, last: str, b: str, e: Edit) -> list[Edit]:
    """praRamati, praRipatati, prahiRoti, pramARa (8.4.14-34). The preverb's r must still reach the n."""
    from .joining import trigger_open, with_n
    if "n" not in b or not (last in L.N_TRIGGERS or last == "duH" or a[-1] in "aAi" and trigger_open(a) and set(_chains()[a]) & L.N_TRIGGERS):
        return [e]
    if e.drop_b > 1 or (last == "duH" and b[0] != "n"):
        return [e]
    place, rule, only, first = _n_place(last, b)
    if place is None or not _reaches(b[:place]):
        return [e]
    turned = with_n(e, b, place, rule)
    return [turned] if only else [turned, e] if first else [e, turned]


def _reaches(between: str) -> bool:
    from .joining import _TRANSPARENT
    return all(c in _TRANSPARENT for c in between)


def _n_place(last: str, b: str) -> tuple[int | None, str, bool, bool]:
    """Which n of b turns: (place, rule, the only result, the usual result)."""
    if b[0] == "n":
        return _initial_n(last, b)
    if b.startswith(("hino", "hinu", "hinv")):
        return 2, "8.4.15", True, True
    if b.startswith(("mInA", "mInI", "mIna")):
        return 2, "8.4.15", True, True
    if b.startswith(("anit", "anim", "anih", "aniz", "Anit")):
        return 1, "8.4.19", True, True
    if b.startswith("van") and b[3:4] in tuple("aeAI"):
        return 2, "8.4.5", False, True
    if b.startswith("han") and b[3:4] and b[3] in VOWELS + "ymv":
        return 2, "8.4.23" if b[3] in "mv" else "8.4.22", b[3] not in "mv", True
    found = list(_KRT_N.finditer(b))
    if not found:
        return None, "", False, False
    place = found[0].start()
    if b.endswith("Ani") and place == len(b) - 2:
        return place, "8.4.16", False, True
    if b.startswith(L.KRT_N_BARRED):
        return None, "", False, False
    vowel_root = re.match(r"(?:[yvhmpKgG]?[yv]?An|ayan|hIn)", b) is not None
    return place, "8.4.29", vowel_root, True


def _initial_n(last: str, b: str) -> tuple[int | None, str, bool, bool]:
    if b.startswith(L.NO_RETROFLEX_N):
        return None, "", False, False
    if last == "duH":                                        # the varttika on 8.4.14 bars it, Whitney 192a allows it
        return 0, "8.4.14", False, False
    if b.startswith(L.OPTIONAL_NI):
        return 0, "8.4.33", False, True
    if b.startswith(_ROOT_N):
        return 0, "8.4.14", last != "niH" or not b.startswith("nAm"), True
    if b.startswith("ni"):
        if b[2:].startswith(L.NI_ROOTS):
            return 0, "8.4.17", False, True
        return (None, "", False, False) if b[2:3] in tuple("kK") else (0, "8.4.18", False, False)
    return 0, "8.4.14", False, False



"""Joins inside a word: root or stem + ending (notes 02 section 6).

Unlike words in a sentence, a stem is not voiced by a following vowel, semivowel or nasal: vAc + ya = vAcya.
Only sounds are handled. Changes that belong to word formation (guna, dropped stem vowels, inserted i) are the
work of `sanstok.forms`; give the stem as it stands before the ending: boD + sya = Botsya, kar + tum = kartum.
"""

from __future__ import annotations

import re
from functools import lru_cache

from ..text.sounds import GLIDE, GUNA, LENGTHEN, NASALS, SHORT, STOPS, VOWELS, VRDDHI, aspirated, nasal_of, voiced, voiceless
from .edges import edits
from .pausal import H_TO_K, H_TO_T, J_TO_W, pausa
from .shapes import NONE, Joined

PADA_ENDINGS = ("ByAm", "ByAM", "Bis", "BiH", "Byas", "ByaH", "su")       # a stem before these is treated as a word (1.4.17)
_J_TO_Z = (*J_TO_W, "sraj", "marj", "Barj", "vraSc", "vfSc")              # 8.2.36, with the strengthened forms
_H_BOTH = ("druh", "droh", "muh", "moh", "snih", "sneh", "snuh", "snoh")  # 8.2.33
_H_TO_G = (*H_TO_K, "doh", "deh")
_H_O = ("vah", "sah")                                                     # voQum, soQum (6.3.112)
_NO_THROWBACK_LEFT = ("daD", "DaD")
_N_FIXED = ("kzuBn", "tfpn")                                              # 8.4.39
_THROUGH = frozenset(VOWELS + "hyvrkKgGNpPbBmM")
_N_BEFORE = frozenset(VOWELS + "nmyv")


@lru_cache(maxsize=65536)
def join_inside(a: str, b: str) -> list[Joined]:
    """Stem + ending, usual form first."""
    out: dict[str, Joined] = {}
    for stem, end, at, rules in _seams(a, b):
        text, more = _finish(stem, end)
        out.setdefault(text, Joined(text, (*rules, *more), min(at, _first_change(a, text))))
    return list(out.values())


def _first_change(a: str, text: str) -> int:
    """How much of the stem still stands, not counting a breath thrown back to its head (buD, But)."""
    for k, c in enumerate(a):
        if text[k : k + 1] != c and text[k : k + 1] != aspirated(c):
            return k
    return len(a)


def _seams(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    """(changed stem, changed ending, where the change begins, rules)."""
    x, y = a[-1], b[0]
    if x in VOWELS:
        return _after_vowel(a, b) if y in VOWELS else _vowel_consonant(a, b)
    if y in VOWELS:
        if x == "C" and a[-2:-1] in tuple(VOWELS):
            return [(a[:-1] + "cC", b, len(a) - 1, ("6.1.73", "8.4.40"))]
        return [(a, b, len(a), ())]
    if b in PADA_ENDINGS:
        return _as_word(a, b)
    if x == "H":
        return [(a[:-1] + "s", b, len(a) - 1, ())] if y in "tT" else [(a, b, len(a), ())]
    if y in "yvrlmnNYR":
        return _before_sonant(a, b)
    return _before_obstruent(a, b)


# ------------------------------------------------------------------ vowels

def _after_vowel(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    x, y, rest, at = a[-1], b[0], b[1:], len(a) - 1
    base = a[:-1]
    if x in "aA":
        if y in "aA":
            long = (base + "A", rest, at, ("6.1.101",))
            if x == "a" and y == "a":
                short = (base + "a", rest, at, ("6.1.97",) if b not in ("m", "am", "aM") else ("6.1.107",))
                return [long, short] if b in ("as", "aH") else [short, long]
            return [long]
        if y in "eo" and x == "a":
            return [(base + y, rest, at, ("6.1.97",)), (base + VRDDHI[y], rest, at, ("6.1.88",))]
        if y in "eEoO":
            return [(base + VRDDHI[y], rest, at, ("6.1.88",))]
        joined = (base + GUNA[y], rest, at, ("6.1.87",))
        return [joined, (base, b, at, ("6.4.148",))] if y in "iI" and x == "a" else [joined]
    if x in GLIDE:
        glide = (base + GLIDE[x], b, at, ("6.1.77",))
        if x in "iIuU":
            split = (base + ("iy" if x in "iI" else "uv"), b, at, ("6.4.77",))
            if not any(c in VOWELS for c in base):
                return [split, glide]
            if x in "uU" and len(base) > 1 and base[-2] not in VOWELS:
                return [split, glide]                                     # Saknuvanti, but cinvanti (6.4.87)
        if LENGTHEN[x] == LENGTHEN.get(y):
            return [(base + LENGTHEN[x], rest, at, ("6.1.101",))]
        return [glide]
    return [(base + {"e": "ay", "o": "av", "E": "Ay", "O": "Av"}[x], b, at, ("6.1.78",))]


def _vowel_consonant(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    if a[-1] in "oO" and b[0] == "y":
        return [(a[:-1] + ("av" if a[-1] == "o" else "Av"), b, len(a) - 1, ("6.1.79",))]
    if b[0] == "C" and a[-1] in SHORT:
        return [(a + "c", b, len(a), ("6.1.73", "8.4.40"))]
    return [(a, b, len(a), ())]


# ------------------------------------------------------------------ consonants

def _as_word(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    """vAc + Bis = vAgBis, manas + Bis = manoBis, rAjan + su = rAjasu."""
    if a[-1] == "r":
        stem = _long_before_rv(a)
        return [(stem, b, len(a) - (2 if stem != a else 0), ("8.2.76",) if stem != a else ())]
    if a[-1] == "n":
        if a.endswith("ahan"):
            return _as_word(a[:-1] + "s", b)
        return [(a[:-1], b, len(a) - 1, ("8.2.7",))]
    word = pausa(a)
    out = []
    for e in edits(word[-2:], b[:2], "compound", NONE):
        if e.mid.endswith("t") and e.drop_a == 0 and word[-1] != "w":
            continue
        kept = word[: len(word) - e.drop_a] + e.mid
        out.append((kept, b[e.drop_b :], min(len(a) - 1, _first_change(a, kept)), e.rules))
    return out


def _long_before_rv(a: str) -> str:
    """gir + Bis = gIrBis, div + yati = dIvyati (8.2.76-77), but not kur and Cur (8.2.79)."""
    if len(a) > 1 and a[-1] in "rv" and a[-2] in "iu" and a not in ("kur", "Cur") and sum(c in VOWELS for c in a) == 1:
        return a[:-2] + LENGTHEN[a[-2]] + a[-1]
    return a


def _before_sonant(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    x, y, at = a[-1], b[0], len(a)
    if y == "n":
        if x in "cj":
            return [(a, "Y" + b[1:], at, ("8.4.40",))]
        if x in "zwWqQR":
            return [(a, "R" + b[1:], at, ("8.4.41",))]
    if x == "m" and y in "mv":
        return [(a[:-1] + "n", b, at - 1, ("8.2.65",))]
    stem = _long_before_rv(a)
    if stem != a:
        long = (stem, b, at - 2, ("8.2.77",))
        return [long, (a, b, at, ("8.2.79",))] if y == "y" else [long]
    return [(a, b, at, ())]


def _before_obstruent(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    x, y, at = a[-1], b[0], len(a) - 1
    if x in "nmR" or x in "NY":
        if y in STOPS:
            return [(a[:-1] + nasal_of(y), b, at, ("8.3.24", "8.4.58"))]
        return [(a[:-1] + "M", b, at, ("8.3.24",))] if x in "nm" else [(a, b, at + 1, ())]
    if x in "rylv" or x == "M":
        stem = _long_before_rv(a)
        return [(stem, b, at - 1, ("8.2.77",))] if stem != a else [(a, b, at + 1, ())]
    if x == "h":
        return _after_h(a, b)
    if x == "s":
        return _after_s(a, b)
    if a.endswith(("kz", "Sc", "jj", "sj", "cC")):
        a, x, at = a[:-2] + ("z" if a.endswith(("kz", "cC")) or _to_z(a) else "j"), "", at - 1
        x = a[-1]
        rules: tuple[str, ...] = ("8.2.29",)
    else:
        rules = ()
    if x in "SCz" or (x == "j" and _to_z(a)):
        return _after_z(a, b, at, (*rules, *(() if x == "z" else ("8.2.36",))))
    if x in "cj":
        a, x, rules = a[:-1] + ("k" if x == "c" else "g"), "k" if x == "c" else "g", (*rules, "8.2.30")
    return _stop_meets(a, b, at, rules)


def _to_z(a: str) -> bool:
    return a.endswith(_J_TO_Z) and not a.endswith("tyaj")


def _after_z(a: str, b: str, at: int, rules: tuple[str, ...]) -> list[tuple[str, str, int, tuple[str, ...]]]:
    y = b[0]
    if y in "tT":
        return [(a[:-1] + "z", ("w" if y == "t" else "W") + b[1:], at, (*rules, "8.4.41"))]
    if y == "s":
        return [(_settle(a[:-1], "k"), b, at, (*rules, "8.2.41"))]
    if y == "D":
        return [(_settle(a[:-1], "q"), "Q" + b[1:], at, (*rules, "8.4.41", "8.4.53"))]
    return [(_settle(a[:-1], "w" if y in "kKpPcCwW" else "q"), b, at, rules)]


def _after_s(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    if b[0] == "s":
        dental = (a[:-1] + "t", b, len(a) - 1, ("7.4.49",))
        same = (a, b, len(a), ())
        return [dental, same] if b[1:2] == "y" else [same, dental]
    if b[0] == "D":
        return [(a[:-1], b, len(a) - 1, ("8.2.25",))]
    if b[0] in "tT" and a[-2:-1] in tuple("iIuUeo"):                      # jyotis + tva = jyotizwva (8.3.101)
        return [(a[:-1] + "z", ("w" if b[0] == "t" else "W") + b[1:], len(a) - 1, ("8.3.59", "8.4.41"))]
    return [(a, b, len(a), ())]


def _after_h(a: str, b: str) -> list[tuple[str, str, int, tuple[str, ...]]]:
    at = len(a) - 1
    if a.endswith(H_TO_T):
        return _stop_meets(a[:-1] + "D", b, at, ("8.2.34",))
    to_g = _stop_meets(a[:-1] + "G", b, at, ("8.2.32",))
    if a.endswith(_H_TO_G) and not a.endswith(_H_BOTH):
        return to_g
    if b[0] in "tTD":                                                     # lih + ta = lIQa (8.2.31, 8.4.41, 8.3.13)
        short = a[-2:-1]
        vowel = "o" if a.endswith(_H_O) else short if short == "f" else LENGTHEN.get(short, short)
        cerebral = [(a[:-2] + vowel, "Q" + b[1:], at - 1, ("8.2.31", "8.2.40", "8.4.41", "8.3.13", "6.3.112" if vowel == "o" else "6.3.111"))]
    else:
        cerebral = _after_z(_throwback(a[:-1]) + "z", b, at, ("8.2.31",))
    return [*to_g, *cerebral] if a.endswith(_H_BOTH) else cerebral


def _stop_meets(a: str, b: str, at: int, rules: tuple[str, ...]) -> list[tuple[str, str, int, tuple[str, ...]]]:
    """A stop before a stop or sibilant: breath and voice (8.2.37-40, 8.4.53-55)."""
    x, y, base = a[-1], b[0], a[:-1]
    if x in "GJQDB":
        if y in "tT" and not a.endswith(_NO_THROWBACK_LEFT):
            end, rules = "D" + b[1:], (*rules, "8.2.40", "8.4.53")
            return _maybe_thin(_settle(base, voiced(x)), _match_retroflex(x, end), at, rules)
        if y == "s" or b.startswith("Dv") or a.endswith(_NO_THROWBACK_LEFT):
            base, rules = _throwback(base), (*rules, "8.2.38" if a.endswith(_NO_THROWBACK_LEFT) else "8.2.37")
    if y in "gGjJqQdDbB":
        return _maybe_thin(_settle(base, voiced(x)), _match_retroflex(x, b), at, (*rules, "8.4.53"))
    changed = voiceless(x)
    if changed != a[-1]:
        rules = (*rules, "8.4.55")
    return _maybe_thin(_settle(base, changed), _match_retroflex(x, b), at if changed != x or rules else at + 1, rules)


def _match_retroflex(x: str, b: str) -> str:
    """Iq + te = Iwwe (8.4.41)."""
    return {"t": "w", "T": "W", "D": "Q"}.get(b[0], b[0]) + b[1:] if x in "wWqQ" else b


def _settle(base: str, stop: str) -> str:
    """Put the new stop after the stem, and give a nasal before it the same place: yuYj + te = yuNkte."""
    if base and base[-1] in NASALS and base[-1] != "m" or base[-1:] == "M":
        base = base[:-1] + nasal_of(stop)
    return base + stop


def _maybe_thin(a: str, b: str, at: int, rules: tuple[str, ...]) -> list[tuple[str, str, int, tuple[str, ...]]]:
    """rundDas or runDas: between a nasal and a like stop, a stop may drop (8.4.65)."""
    full = (a, b, at, rules)
    if len(a) > 1 and a[-2] in NASALS and b[0] in STOPS and nasal_of(b[0]) == a[-2] == nasal_of(a[-1]):
        return [full, (a[:-1], b, at, (*rules, "8.4.65"))]
    return [full]


def _throwback(base: str) -> str:
    """boD + sya = Botsya: the lost breath moves to b g d at the head of the root (8.2.37)."""
    m = re.search(r"[bgd](?=r?[aAiIuUfFeEoO][nmNYRM]?$)", base)
    return base[: m.start()] + aspirated(m[0]) + base[m.end() :] if m else base


# ------------------------------------------------------------------ s to z, n to R, over the finished word

def _finish(stem: str, end: str) -> tuple[str, tuple[str, ...]]:
    rules: tuple[str, ...] = ()
    if stem[-2:] in ("ns", "ms") and end[:1] in tuple(VOWELS):
        stem, rules = stem[:-2] + "Ms", ("8.3.24",)                       # yaSAns + i = yaSAMsi
    if end[:1] == "s" and _s_turns(stem, end):
        end = "z" + {"t": "w", "T": "W", "n": "R"}.get(end[1:2], end[1:2]) + end[2:]
        rules += ("8.3.59",)
        if stem[-1] == "s":
            stem, rules = stem[:-1] + "z", (*rules, "8.4.41")             # havizzu
    elif end[:1] in tuple(VOWELS) and re.search(r"(?<!pu)(?<!hi)(?<!ni)(?:[iu]|[IU]M|[iu]M)s$", stem) and any(c in VOWELS for c in stem[:-2]):
        stem, rules = stem[:-1] + "z", (*rules, "8.3.59")                       # havis + A = havizA
    word = stem + end
    turned = retroflex(word, max(len(stem) - 1, 0))
    return turned, (*rules, "8.4.2") if turned != word else rules


def _s_turns(stem: str, end: str) -> bool:
    if end[1:2] in ("", "r") or end in ("sAt", "sAd") or not stem:
        return False
    before = stem[-1]
    if before in "HMSzs":
        before = stem[-2:-1] if before != "M" else ""
        return bool(before) and before in "iIuUfFeEoO"
    return before in "iIuUfFxXeEoOkKgGNrylvh"


@lru_cache(maxsize=65536)
def retroflex(word: str, start: int = 0) -> str:
    """Turn n to R after r z f F of the same word when only vowels, h y v r, k- and p-sounds stand between (8.4.1-2)."""
    if "n" not in word[start:] or word.startswith(_N_FIXED):
        return word
    out, live = list(word), False
    for i, c in enumerate(word):
        if c in "rzfF":
            live = True
        elif c == "n" and live:
            if i >= start and word[i + 1 : i + 2] in _N_BEFORE and (word[i + 1 : i + 2] != "n" or word[i + 2 : i + 3] in _N_BEFORE):
                out[i] = "R"
                if word[i + 1] == "n":
                    out[i + 1] = "R"
            live = False
        elif c not in _THROUGH:
            live = False
    return "".join(out)



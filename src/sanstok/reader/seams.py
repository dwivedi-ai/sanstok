"""Where one word may end and the next begin. The rules all live in `sandhi`; this asks it about small windows, so that the
answers can be kept: most windows of two sounds before and eight after come back again and again.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from functools import lru_cache
from itertools import pairwise
from math import log10
from typing import NamedTuple

from .. import sandhi
from ..dictionary import lookup
from ..sandhi.joining import is_special
from ..text.sounds import CONSONANTS, VOICELESS, VOWELS

_FILLER = "ka"                                               # keeps a window from looking like a whole short word
AFTER = 8                                                    # sounds after the cut that can matter
_LONG_ENOUGH = 6                                             # words with joins of their own are at most this long


class Seam(NamedTuple):
    """The first word is what stood before the cut + `tail`; the second is `head` + what follows after `size` letters."""
    tail: str
    size: int
    head: str
    rules: tuple[str, ...]
    usual: bool                                              # False: common print would have put a space here
    r_final: bool


@lru_cache(maxsize=30_000)
def seams(before: str, after: str, context: str) -> tuple[Seam, ...]:
    """Ways to cut between `before` (the last sounds of the first word, or all of it) and `after`."""
    window = _FILLER + before[-2:] if len(before) >= 2 else before
    out = []
    for s in sandhi.splits(window + after, len(window), context=context):
        size = s.end - s.start
        rest = after[size:]
        if _odd_right(s, after):
            continue
        if s.right.endswith(rest) and not s.flags & {"dual", "particle"} and " " not in s.right[: len(s.right) - len(rest)]:
            out.append(Seam(s.left[len(window):], size, s.right[: len(s.right) - len(rest)], s.rules, s.usual_spacing and not s.right_flags,
                            "r_final" in s.flags))
    if context == "sentence":
        out += _without_avagraha(before, after)
    return tuple(dict.fromkeys(out))


def _odd_right(s: sandhi.Split, after: str) -> bool:
    """A few second words swallow an a before them, as in Siva + ehi (6.1.95). Only e and o can show it; elsewhere it is noise."""
    return bool(s.right_flags) and after[:1] not in ("e", "o")


def _without_avagraha(before: str, after: str) -> list[Seam]:
    """ko pi, kopi for ko'pi: often written, so it is read; the shape is for the checker to judge."""
    if after[:1] in ("o", "e") and len(after) > 2 and after[1] in CONSONANTS:
        return [Seam("aH" if after[0] == "o" else "e", 1, "a", (), False, False)]
    return []


@lru_cache(maxsize=20_000)
def allowed(word: str, seam: Seam, kept: str, after: str) -> bool:
    """Whether this very word can make this seam. Only a few words have rules of their own, and only some visargas stand for r."""
    if seam.r_final and not ends_in_r(word):
        return False
    if len(word) > _LONG_ENOUGH or not seam.rules or not is_special(word, "k", "sentence"):
        return True
    return any(s.left == word and s.right == seam.head + after[seam.size:] for s in sandhi.splits(kept + after, len(kept), context="sentence"))


@lru_cache(maxsize=10_000)
def ends_in_r(word: str) -> bool:
    """punaH, prAtaH, and vocatives such as pitaH."""
    return bool(lookup._kosha().get(word[:-1] + "r"))


# ------------------------------------------------------------------ across a space

class Border(NamedTuple):
    """What the words on both sides of a space are when they stand alone."""
    left: str
    right: str
    kept: int                                                # letters of the first chunk that belong to the word unchanged
    skipped: int                                             # letters of the second chunk that the join changed
    rules: tuple[str, ...]
    price: float
    only: str = ""                                           # the first chunk must end in this very word
    manner: str = ""                                         # "joined" or "apart", where the two manners of writing differ


_UNPRINTED = 1.5                                             # allowed by rule, but print does not do it across a space
_MISJOINED = 2.5                                             # rAmo before p, yady as a whole word: no rule makes this shape here


@lru_cache(maxsize=5_000)
def borders(first: str, second: str) -> tuple[Border, ...]:
    """Every way to read the space between two chunks: joined by rule, simply left apart, or joined wrongly."""
    found: dict[tuple[str, str], Border] = {}

    def add(left: str, right: str, kept: int, skipped: int, rules: tuple[str, ...], price: float, only: str = "", manner: str = "") -> None:
        old = found.get((left, right))
        if left and right and (old is None or price < old.price):
            found[left, right] = Border(left, right, kept, skipped, rules, price, only, manner)

    short = len(first) <= _LONG_ENOUGH
    window = first if short else _FILLER + first[-3:]
    cut = len(first) - len(window)
    after = second[:AFTER]
    for i in range(max(1, len(window) - 2), len(window) + 1):
        for s in sandhi.splits(f"{window} {after}", i, context="sentence"):
            taken = s.end - len(window) - 1
            if s.end <= len(window) or not s.right.endswith(after[max(taken, 0):]) or _odd_right(s, after):
                continue
            left = first[: cut + i] + s.left[i:]
            head = s.right[: len(s.right) - len(after) + max(taken, 0)]
            if "r_final" in s.flags and not ends_in_r(left) or not short and s.rules and is_special(left, "k", "sentence"):
                continue
            right = head + second[max(taken, 0):]
            if left + "H" in _LOSE_VISARGA and right[0] in CONSONANTS:       # sa gacCati is saH, and nothing else
                continue
            # tAn na is tAn; for tAm print has tAM na. ftu asti is not ftU: the shortening of 6.1.127 is a rule of old grammarians.
            unprinted = first[-1] in "nYRN" and left[-1] == "m" or "6.1.127" in s.rules
            as_typed = (left, right) == (first, second) or left in _LOSE_VISARGA
            add(left, right, cut + i, max(taken, 0), s.rules, _UNPRINTED if unprinted else 0.0, manner="" if as_typed else "joined")
    alone = sandhi.pausa(first)
    clash = first[-1] in VOWELS and second[0] in VOWELS and len(first) > 1
    if (first + "H", second) not in found or first + "H" not in _LOSE_VISARGA:
        price = 0.0 if alone == first or first[-1] == "M" else 0.6 if len(alone) == len(first) else _MISJOINED
        add(alone, second, len(first) - (alone != first), 0, (), price, manner="apart" if clash else "")
    if first[-1] == "o" and (second[0] in VOICELESS or second[0] in VOWELS):
        add(first[:-1] + "aH", second, len(first) - 1, 0, (), _MISJOINED)
    if not short:
        for word in _LOSE_VISARGA:                           # apataccEza BUmO: ca + ezaH
            if first.endswith(word[-3:-1]) and (rules := _loses_visarga(word, after)):
                add(first + "H", second, len(first), 0, rules, 0.0, only=word)
    return tuple(found.values())


def habit(groups: Iterable[Sequence[str]]) -> dict[str, float]:
    """The price of each manner of writing, from the places in the text that leave no doubt: rAmaH gacCati and iti aham are
    apart; rAmo gacCati, ityaham, so'pi and very long chunks are joined. One who writes SezaH eva means vA, not vE, by "vA api"."""
    apart, joined = _BEFORE_READING
    for chunks in groups:
        joined += sum("'" in c[1:] or len(c) >= _LITERARY for c in chunks)
        for first, second in pairwise(chunks):
            end, after = first[-1], second[0]
            voiced = after not in VOICELESS and after != "'"
            if len(first) > 1 and voiced and (end == "H" or end in _HARD or end in "iIuUf" and after in VOWELS):
                apart += 1
            elif after == "'" or end in _ONLY_BEFORE_ANOTHER or end == "o" and len(first) > 3 and voiced:
                joined += 1
    whole = apart + joined
    return {"apart": round(-log10(apart / whole), 1), "joined": round(-log10(joined / whole), 1), "": 0.0}


_BEFORE_READING = 1.5, 0.5                                   # spaces of each kind taken as seen: a short text is mostly a learner's
_LITERARY = 14                                               # letters; a learner's longest words are shorter
_HARD = "kwtp"
_ONLY_BEFORE_ANOTHER = "gqdbjSzsryvY"                        # no word ends so before a pause


_LOSE_VISARGA = ("saH", "ezaH")


def goes_apart(word: str, seam: Seam, after: str) -> bool:
    """sa putraH is always written apart, so that saputraH is "with a son"."""
    return word.removesuffix("H") + "H" in _LOSE_VISARGA and (seam.head or after)[:1] in CONSONANTS


def _loses_visarga(word: str, after: str) -> tuple[str, ...]:
    bare = word[:-1]
    return next((s.rules for s in sandhi.splits(f"{bare} {after}", len(bare), context="sentence") if s.left == word and s.right == after), ())


def last_shapes(chunk: str) -> tuple[Border, ...]:
    """The last chunk before a pause."""
    alone = sandhi.pausa(chunk)
    out = [Border(alone, "", len(chunk) - (alone != chunk), 0, (), 0.0 if alone == chunk or chunk[-1] == "M" else 0.6)]
    if chunk[-1] == "o" and len(chunk) > 2:                  # rAmo at the end: the writer kept the shape of a join
        out.append(Border(chunk[:-1] + "aH", "", len(chunk) - 1, 0, (), _MISJOINED))
    return tuple(out)

"""Is this text that answer? Words may stand in any order, joined by sandhi or apart.

The answer is built up word by word, in every order and with every permitted join, and dropped as soon as its letters
leave the learner's text. So only correct sandhi is accepted, and a wrong join is never excused.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from functools import lru_cache
from typing import NamedTuple

from .. import dictionary, sandhi, text
from ..text.sounds import CONSONANTS, VOWELS
from .typed import fold

GAP = "|"                                          # a place where a space may stand

_NASAL = str.maketrans({c: "m" for c in "MNYRn"} | {" ": None, "'": None, GAP: None})
_OPTIONAL_SHORT = "6.1.127"
_BLUR = 3                                          # letters at the end of a word that the next word may still change


class Match(NamedTuple):
    joins: int                                     # places where the learner joined words with a change of sound
    same_order: bool                               # the words stand in the order of our answer
    spaces: bool                                   # every space stands between two words
    avagraha: bool                                 # no avagraha is missing where the space makes it necessary

    @property
    def clean(self) -> bool:
        return self.spaces and self.avagraha


class _Joint(NamedTuple):
    at: int                                        # letters of the first word that stay
    middle: str                                    # what stands between, with GAP where a space may be
    used: int                                      # letters of the second word used up
    changed: bool


# ------------------------------------------------------------------ what may happen between two words

@lru_cache(maxsize=20000)
def joints(a: str, b: str) -> tuple[_Joint, ...]:
    """Two words apart, and joined in every permitted way. `a` may also be written in pause form when it was not."""
    out = [_Joint(len(a), GAP, 0, False)]
    if not a or not b or "'" in (a[-1], b[0]):
        return tuple(out)
    dual = _only_dual(a) if a[-1] in "IUe" and b[0] in VOWELS else False
    for joined in sandhi.join(a, b, a_flags={"dual"} if dual else frozenset()):
        whole, at = joined.text, joined.at
        if whole[:at] != a[:at] or a[-1] in "IUF" and _OPTIONAL_SHORT in joined.rules:
            continue                               # sundari asti for sundarI asti: far more often a slip; the grader speaks of it
        rest = whole[at:]
        used = _used(rest, b)
        middle = rest[: len(rest) - (len(b) - used)]
        out.append(_Joint(at, _with_gap(a, b, at, middle, used), used, True))
    seen: dict[tuple[int, str, int], _Joint] = {}
    for j in out:
        plain = text.normalize(j.middle.replace(GAP, " ") + " ").strip() if j.middle.startswith("M") and GAP in j.middle else None
        if plain == "m":                           # grAmaM gacCati is grAmam gacCati
            j = _Joint(j.at, "m" + GAP, j.used, False)
        if j.at == len(a) and j.middle.strip(GAP) == "" and not j.used or a[j.at :] + GAP == j.middle and not j.used:
            j = _Joint(len(a), GAP, 0, False)
        seen.setdefault((j.at, j.middle, j.used), j)
    return tuple(seen.values())


def _used(rest: str, b: str) -> int:
    """How many letters of the second word the join has changed."""
    same = 0
    while same < min(len(rest), len(b)) and rest[-1 - same] == b[-1 - same]:
        same += 1
    return len(b) - same


def _with_gap(a: str, b: str, at: int, middle: str, used: int) -> str:
    if " " in middle:
        return middle.replace(" ", GAP)
    if "'" in middle:
        return middle.replace("'", GAP + "'")
    if used == 0:
        merged = a[-1] in VOWELS and b[0] in VOWELS and not middle        # sA + AgacCati: one vowel for two
        return middle if merged or middle[-1:] in tuple(VOWELS) else middle + GAP
    if len(middle) > 1 and middle[-1] in CONSONANTS and middle[-2] in CONSONANTS:
        return middle[:-1] + GAP + middle[-1]
    return middle


@lru_cache(maxsize=4096)
def _only_dual(word: str) -> bool:
    found = dictionary.lookup_form(word)
    return bool(found) and all(a.features.number == 2 for a in found)


# ------------------------------------------------------------------ the search

def find(sentences: Sequence[Sequence[Sequence[str]]], typed: str, *, fixed: bool = False) -> Match | None:
    """Can `typed` (from `typed.read`) be these sentences? The best way to read it so, or None.

    `sentences` holds units of words (`patterns.units`). With `fixed` the units may not change places.
    """
    typed = fold(typed)
    goal = typed.translate(_NASAL)
    plan = [[tuple(fold(text.normalize(w.replace("~", "M"))) for w in unit) for unit in s] for s in sentences]
    if abs(sum(len(w) for s in plan for u in s for w in u) - len(goal)) > 2 * sum(len(u) for s in plan for u in s) + 4:
        return None
    best: Match | None = None
    for built, joins, same_order in _orders(plan, goal, fixed):
        verdict = _compare(typed, fold(built))
        if verdict is None:
            continue
        found = Match(joins, same_order, *verdict)
        if best is None or _rank(found) > _rank(best):
            best = found
        if best.clean and best.same_order:
            break
    return best


def _rank(m: Match) -> tuple[bool, bool, int]:
    return (m.clean, m.same_order, -m.joins)


def _orders(plan: list[list[tuple[str, ...]]], goal: str, fixed: bool) -> Iterator[tuple[str, int, bool]]:
    if not plan:
        return
    first = plan[0]
    for i in range(1 if fixed else len(first)):
        rest = tuple(k for k in range(len(first)) if k != i)
        yield from _grow("", first[i][0], 0, first[i][1:], 0, rest, plan, goal, fixed, 0, i == 0)


def _grow(done: str, word: str, cut: int, unit: tuple[str, ...], sentence: int, rest: tuple[int, ...], plan: list[list[tuple[str, ...]]],
          goal: str, fixed: bool, joins: int, same_order: bool) -> Iterator[tuple[str, int, bool]]:
    """`done` is settled text; `word` stands after it without its first `cut` letters; `unit` holds the words tied to it."""
    settled = (done + word[cut : max(cut, len(word) - _BLUR)]).translate(_NASAL)
    if not goal.startswith(settled):
        return
    if unit:
        following = [(unit[0], unit[1:], sentence, rest, same_order)]
    elif rest:
        units = plan[sentence]
        following = [(units[i][0], units[i][1:], sentence, tuple(k for k in rest if k != i), same_order and i == rest[0])
                     for i in (rest[:1] if fixed else rest)]
    elif sentence + 1 < len(plan):
        units = plan[sentence + 1]
        following = [(units[i][0], units[i][1:], sentence + 1, tuple(k for k in range(len(units)) if k != i), same_order and i == 0)
                     for i in range(1 if fixed else len(units))]
    else:
        whole = done + word[cut:]
        if whole.translate(_NASAL) == goal:
            yield whole, joins, same_order
        return
    for nxt, tied, where, left, ordered in following:
        for j in joints(word, nxt):
            if j.at < cut:
                continue
            yield from _grow(done + word[cut : j.at] + j.middle, nxt, j.used, tied, where, left, plan, goal, fixed, joins + j.changed, ordered)


def _compare(typed: str, built: str) -> tuple[bool, bool] | None:
    """Letter by letter. (spaces stand between words, no avagraha is missing), or None when a letter differs."""
    spaces = avagraha = True
    i = j = 0
    while i < len(typed) or j < len(built):
        t, b = typed[i : i + 1], built[j : j + 1]
        if b == GAP:
            i += t == " "
            j += 1
        elif t == " ":
            spaces = False
            i += 1
        elif b == "'":
            if t == "'":
                i += 1
            elif i and typed[i - 1] == " ":
                avagraha = False
            j += 1
        elif t == "'" and i and typed[i - 1] == "A":                      # tatrA'pi: an old way to show where two vowels met
            i += 1
        elif t and b and (t == b or _same_nasal(t, b, built[j + 1 :], typed[i + 1 : i + 2])):
            i, j = i + 1, j + 1
        else:
            return None
    return spaces, avagraha


def _same_nasal(typed: str, built: str, after: str, typed_next: str) -> bool:
    """A final m written as the nasal of the next letter, with no space between: vanaYca."""
    if built != "m" or not after.startswith(GAP) or len(after) < 2:
        return False
    following = after[1]
    return typed_next == following and following in CONSONANTS and typed in ("M", text.sounds.nasal_of(following))

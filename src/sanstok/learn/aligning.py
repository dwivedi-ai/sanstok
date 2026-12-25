"""Setting the learner's words beside ours, to find the one that differs."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations

from .. import sandhi
from ..text.sounds import VOWELS
from . import words
from .in_place import Place
from .matching import find
from .slips import FORMS, Slip, compare, compound_of
from .undo import alone, words_in

_FEW = 5                                           # up to this many words every pairing is tried


@dataclass(frozen=True)
class Alignment:
    expected: tuple[str, ...]                      # our words, apart
    matched: int
    slips: tuple[Slip, ...]

    @property
    def cost(self) -> float:
        return sum(s.cost for s in self.slips)


def align(expected: Sequence[str], typed: str, after: str = "") -> Alignment:
    """`typed` is one reading of the learner's text; `expected` the words of one answer in pause form; `after` the
    word that follows both, when only a part of a sentence was written."""
    tokens = typed.split()
    left = list(expected)
    rest: list[tuple[str, str]] = []               # tokens still unexplained, each with the word after it
    slips: list[Slip] = []
    for i, token in enumerate(tokens):
        following = tokens[i + 1] if i + 1 < len(tokens) else after
        if found := next((w for w in _shapes(token, following) if w in left), None):
            left.remove(found)
        else:
            rest.append((token, following))
    rest = _written_apart(rest, left, slips)
    rest = _with_a_small_word(_written_together(rest, left, slips), left)
    slips += _pair(rest, left)
    return Alignment(tuple(expected), len(expected) - sum(1 for s in slips if s.expected), tuple(slips))


@lru_cache(maxsize=8192)
def _shapes(token: str, following: str) -> tuple[str, ...]:
    """The token itself and the words it may be before the next one."""
    out = [token]
    if token in ("sa", "eza") and following and not following.startswith("a"):
        out.append(token + "H")
    return (*out, *alone(token, following))


def _written_apart(rest: list[tuple[str, str]], left: list[str], slips: list[Slip]) -> list[tuple[str, str]]:
    """One word of ours that the learner wrote as two."""
    out, i = [], 0
    while i < len(rest):
        token, following = rest[i]
        if i + 1 < len(rest) and following == rest[i + 1][0] and token + following in left:
            left.remove(token + following)
            slips.append(Slip("space", token + following, f"{token} {following}"))
            i += 2
        else:
            out.append(rest[i])
            i += 1
    return out


def _written_together(rest: list[tuple[str, str]], left: list[str], slips: list[Slip]) -> list[tuple[str, str]]:
    """Several words of ours in one token: all of them right, or one right and the other left over."""
    out = []
    for token, following in rest:
        if len(token) < 4:
            out.append((token, following))
            continue
        if all_of := _several(token, left):
            for w in all_of:
                left.remove(w)
            continue
        if part := _one_of_two(token, left):
            right, other = part
            left.remove(right)
            if whole := next((w for w in left if compound_of(token, w, right)), right if token == "sva" + right else ""):
                if whole in left:                  # nadIsamIpe for nadyAH samIpe
                    left.remove(whole)
                slips.append(Slip("compound", whole, token))
                continue
            if other in left:                      # both are ours, but they do not join like this: tatrasti
                left.remove(other)
                slips.append(Slip("sandhi", f"{right} {other}" if token[:2] == right[:2] else f"{other} {right}", token))
                continue
            out.append((other, following))
            continue
        out.append((token, following))
    return out


def _with_a_small_word(rest: list[tuple[str, str]], left: list[str]) -> list[tuple[str, str]]:
    """sadEva, ko'sO: one of our words, rightly joined to one that is not in our answer."""
    out = []
    for token, following in rest:
        parts = next((p for p in words_in(token) if any(w in left for w in p)), None)
        if parts is None:
            out.append((token, following))
            continue
        for w, after in zip(parts, (*parts[1:], following), strict=True):
            if w in left:
                left.remove(w)
            else:
                out.append((w, after))
    return out


def _several(token: str, left: list[str]) -> tuple[str, ...] | None:
    for size in (2, 3):
        if len(left) < size or size == 3 and len(left) > _FEW + 1:
            continue
        for order in permutations(dict.fromkeys(left), size):
            if token[:1] == order[0][:1] and (m := find([[order]], token, fixed=True)) and m.clean:
                return order
    return None


def _one_of_two(token: str, left: list[str]) -> tuple[str, str] | None:
    best: tuple[float, str, str] | None = None
    for i in range(1, len(token)):
        for s in sandhi.splits(token, i, "sentence"):
            for right, other in ((s.left, s.right), (s.right, s.left)):
                if right not in left or len(other) < 2 or len(right) < 2:
                    continue
                others = [w for w in left if w != right]
                if not others:
                    continue
                cost = min(compare(w, other).cost for w in others if w != other) if other not in others else 0
                if cost < 5 and (best is None or cost < best[0]):
                    best = cost, right, other
    if best is None:
        return None
    whole = min((compare(w, token).cost for w in left if w != token), default=9.0)
    return best[1:] if best[0] < whole else None


def in_place(a: Alignment, places: dict[str, Place]) -> Alignment:
    """The same slips, named by what our words are in their own sentence."""
    return Alignment(a.expected, a.matched, tuple(_renamed(s, places.get(s.expected)) for s in a.slips))


def _renamed(s: Slip, place: Place | None) -> Slip:
    if place is None or s.want is None or not s.typed or " " in s.typed + s.expected:
        return s
    again = compare(s.expected, s.typed, place)
    if again.kind == "word" and not place.fits(words.readings(s.expected)[0].features):
        return s                                   # suKam is a noun before it is an adverb
    return s if again.want is None and again.kind in ("unknown", "letters") else again


def _pair(rest: list[tuple[str, str]], left: list[str]) -> list[Slip]:
    """The cheapest pairing of what is left on both sides."""
    if not rest or not left:
        return [Slip("missing", w) for w in left] + [Slip("extra", "", t) for t, _ in rest]
    table = [[_compare(w, token, following) for token, following in rest] for w in left]
    if len(left) <= _FEW and len(rest) <= _FEW:
        chosen = _best_pairs(table)
    else:
        chosen, free = [], set(range(len(rest)))
        for i, row in enumerate(table):
            if free:
                j = min(free, key=lambda k: row[k].cost)
                free.discard(j)
                chosen.append((i, j))
    slips = [table[i][j] for i, j in chosen]
    slips += [Slip("missing", w) for i, w in enumerate(left) if i not in {a for a, _ in chosen}]
    slips += [Slip("extra", "", t) for j, (t, _) in enumerate(rest) if j not in {b for _, b in chosen}]
    return slips


def _best_pairs(table: list[list[Slip]]) -> list[tuple[int, int]]:
    rows, columns = len(table), len(table[0])
    if rows <= columns:
        options = ([(i, j) for i, j in enumerate(p)] for p in permutations(range(columns), rows))
    else:
        options = ([(i, j) for j, i in enumerate(p)] for p in permutations(range(rows), columns))
    return min(options, key=lambda pairs: sum(table[i][j].cost for i, j in pairs))


def _compare(expected: str, token: str, following: str) -> Slip:
    itself = compare(expected, token)
    is_a_form = itself.kind in FORMS and itself.have is not None      # meGAn is "clouds", not a badly joined meGAt
    if not is_a_form and (wrong_join := _wrongly_joined(expected, token)):
        return wrong_join
    if itself.kind in FORMS | {"variant"}:         # a form of the same word as it stands: no need to guess at sandhi
        return itself
    best = min((compare(expected, shape) for shape in _shapes(token, following) if shape != expected), key=lambda s: s.cost)
    return best if best.typed == token else Slip(best.kind, best.expected, token, best.want, best.have, best.entry_id)


def _wrongly_joined(expected: str, token: str) -> Slip | None:
    """bAlako paWati: a real change of sandhi, in a place where it does not happen."""
    changed = {"aH": ("o",), "H": ("r", "s", "S", "z"), "t": ("d", "j", "c", "l", "n"), "n": ("Ms", "MS"), "m": ("N", "Y", "n")}
    for end, shapes in changed.items():
        if expected.endswith(end) and token in {expected[: -len(end)] + x for x in shapes}:
            return Slip("sandhi", expected, token)
    if expected[-1] in "iIuU" and token == expected[:-1] + ("y" if expected[-1] in "iI" else "v") and token[-1] not in VOWELS:
        return Slip("sandhi", expected, token)
    return None

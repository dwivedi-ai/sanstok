"""Cutting a chunk without spaces into words: the cheapest ways through a net of all known words and all joins.

The net has one node per place and per first letter that a join may have changed, so the work grows with the length of
the chunk, never with the number of ways to cut it. Costs are those of `lexicon`; each cut adds its own.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache
from heapq import nsmallest
from typing import NamedTuple

from . import lexicon
from .make import ONLY_MEMBERS
from .seams import AFTER, Seam, allowed, goes_apart, seams
from .slips import slip_cost

LONGEST_CHUNK = 240                                          # letters; a longer chunk stays whole, as one unknown word
# Prices of a cut. In 40,000 joins inside the chunks of the corpus, 6 in 100 were vowel + consonant, where print normally has a
# space (na tatra); m, H or a vowel changed before a consonant (vanaM gacCati, rAmo gacCati) stood solid less than once in 500,
# and in the writing of a beginner such letters are far more often part of a name.
CUT, ODD_CUT, NEVER_SOLID, MEMBER_CUT = 0.8, 2.0, 6.0, 0.3
# Price of a word that nobody knows. Names have up to a dozen letters; what is longer is more likely a compound with a rare member.
UNKNOWN, UNKNOWN_LETTER, UNKNOWN_LONG, NAME = 4.5, 0.78, 1.5, 12
HOPELESS = 3.0                                               # a way this much dearer than the best is not looked at further


class Piece(NamedTuple):
    """One word or compound member of a chunk."""
    text: str                                                # as it stands alone
    start: int                                               # in the chunk
    end: int
    member: bool
    known: bool
    rules: tuple[str, ...] = ()                              # of the join to the next piece
    follow: int = 0                                          # where the next piece starts, counting letters both share


class Path(NamedTuple):
    cost: float
    pieces: tuple[Piece, ...]


class _Step(NamedTuple):
    cost: float
    back: _Step | None
    piece: Piece | None


def unknown_cost(word: str) -> float:
    return UNKNOWN + UNKNOWN_LETTER * min(len(word), NAME) + UNKNOWN_LONG * max(0, len(word) - NAME)


@lru_cache(maxsize=3_000)
def segment(chunk: str, best: int = 6, *, inside: bool = False) -> tuple[Path, ...]:
    """The cheapest readings, best first. The whole chunk as one unknown word is always among the candidates.

    With `inside` the chunk is one compound: only members, then one inflected last member.
    """
    if len(chunk) > LONGEST_CHUNK:
        return (_whole(chunk),)
    whole = None if inside else _whole(chunk)
    limit = HOPELESS + (unknown_cost(chunk) if whole is None else whole.cost)
    found = _search(chunk, best, inside, False, limit)
    if whole is not None:
        if (not found or found[0].cost > unknown_cost(chunk)) and len(chunk) > 7:
            found += _search(chunk, best, inside, True, limit)
        found.append(whole)
    distinct = {tuple((p.text, p.member) for p in path.pieces): path for path in sorted(found, reverse=True)}
    return tuple(sorted(distinct.values())[:best])


def _whole(chunk: str) -> Path:
    known = lexicon.dictionary_cost(chunk)
    price = known if known is not None else min(unknown_cost(chunk), slip_cost(chunk) or 99.0)
    return Path(price, (Piece(chunk, 0, len(chunk), False, known is not None),))


def _search(chunk: str, best: int, inside: bool, guess: bool, limit: float) -> list[Path]:
    size = len(chunk)
    nodes: list[dict[tuple[str, bool], list[_Step]]] = [{} for _ in range(size + 1)]
    nodes[0]["", inside] = [_Step(0.0, None, None)]
    ends: list[_Step] = []
    for start in range(size):
        for (head, after_member), steps in nodes[start].items():
            steps = nsmallest(best, steps)
            for piece, price, stop, next_head in _arcs(chunk, start, head, after_member, inside, guess):
                if steps[0].cost + price > limit:
                    continue
                target = ends if stop > size else nodes[stop].setdefault((next_head, piece.member), [])
                target.extend(_Step(s.cost + price, s, piece) for s in steps if s.cost + price <= limit)
    return [Path(s.cost, tuple(_unwind(s))) for s in nsmallest(best, ends)]


def _unwind(step: _Step) -> list[Piece]:
    out: list[Piece] = []
    while step.piece is not None:
        out.append(step.piece)
        step = step.back
    out.reverse()
    return [out[0], *(p._replace(start=before.follow) for before, p in zip(out, out[1:]))]


def _arcs(chunk: str, start: int, head: str, after_member: bool, inside: bool, guess: bool) -> Iterator[tuple[Piece, float, int, str]]:
    """Every word that can begin here: the piece, its price, where the next one starts and with which changed letter."""
    word_cost = lexicon.last_cost if after_member else lexicon.free_cost
    size = len(chunk)
    if size - start <= lexicon.LONGEST_WORD:
        word = head + chunk[start:]
        price = word_cost(word, True)
        if price is not None:
            yield Piece(word, start, size, False, True), price, size + 1, ""
        elif guess and len(word) > 3:
            yield Piece(word, start, size, False, False), unknown_cost(word) + 1, size + 1, ""
    for i in range(start, min(size, start + lexicon.LONGEST_WORD)):
        kept = head + chunk[start:i]
        after = chunk[i : i + AFTER]
        if not inside:
            for seam in seams(kept[-2:], after, "sentence"):
                stop, word = i + seam.size, kept + seam.tail
                if stop >= size and not seam.head or stop <= start:
                    continue
                price = word_cost(word, start == 0)
                if price is None:
                    if not guess or len(word) < 4 or not seam.usual:
                        continue
                    price, known = unknown_cost(word) + 1, False
                else:
                    known = True
                    if not allowed(word, seam, kept, after):
                        continue
                end, follow = _shared(chunk, i, seam.size, seam.head)
                yield Piece(word, start, end, False, known, seam.rules, follow), price + _cut_price(word, seam, after), stop, seam.head
        for seam in seams(kept[-2:], after, "compound"):
            stop, stem = i + seam.size, kept + seam.tail
            if stop >= size and not seam.head or stop <= start or stem in ONLY_MEMBERS and size - stop < 3:
                continue
            price = lexicon.member_cost(stem)
            if price is not None:
                end, follow = _shared(chunk, i, seam.size, seam.head)
                yield Piece(stem, start, end, True, True, seam.rules, follow), price + MEMBER_CUT, stop, seam.head


def _cut_price(word: str, seam: Seam, after: str) -> float:
    if goes_apart(word, seam, after) or seam.tail == "m" and "8.4.59" in seam.rules:           # priyaNkA is not priyam kA
        return NEVER_SOLID
    if seam.usual:
        return CUT
    return ODD_CUT if not seam.tail and not seam.rules else NEVER_SOLID


def _shared(chunk: str, at: int, size: int, head: str) -> tuple[int, int]:
    """Where the first word ends and the second starts. A vowel made of two belongs to both; of o' and cC the last sign is
    the second word's."""
    stop = at + size
    if not head:
        return stop, stop
    if size < 2 or chunk[stop - 1] in "aAiIuUeEoOrl":
        return stop, at
    return stop - 1, stop - 1

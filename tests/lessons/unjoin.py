"""Takes joined Sanskrit apart, so that the word tests can look up each word: ityapi -> iti, api."""

from __future__ import annotations

from collections.abc import Callable
from functools import lru_cache

from sanstok.sandhi import splits


def unjoin(written: list[str], is_word: Callable[[str], bool]) -> list[str] | None:
    """The words behind this phrase, the reading with fewest splits first; None if no reading has only known words."""

    @lru_cache(maxsize=None)
    def read(first: str, at: int) -> tuple[str, ...] | None:
        """`first` is what remains of the word before `written[at]`, already in the shape it has alone."""
        rest = written[at:]
        if is_word(first):
            tail = read(rest[0], at + 1) if rest else ()
            if tail is not None:
                return (first, *tail)
        found = []
        if rest:                                  # the join lies in the space: rAmo gacCati
            chunk = f"{first} {rest[0]}"
            for i in range(max(1, len(first) - 2), len(first) + 2):
                found += [(s, at + 1) for s in splits(chunk, i, context="sentence") if " " not in s.left + s.right]
        for i in range(1, len(first)):            # the join lies inside the written word: ityapi
            found += [(s, at) for s in splits(first, i, context="sentence")]
        readings = []
        for s, following in found:
            if s.right and (len(s.right) < len(first) or following > at) and is_word(s.left):
                tail = read(s.right, following)
                if tail is not None:
                    readings.append((s.left, *tail))
        return min(readings, key=len, default=None)

    result = read(written[0], 1) if written else ()
    return None if result is None else list(result)

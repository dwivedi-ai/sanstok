"""The shapes this package returns."""

from __future__ import annotations

from typing import Literal, NamedTuple

Context = Literal["sentence", "compound", "prefix", "inside"]
CONTEXTS: tuple[Context, ...] = ("sentence", "compound", "prefix", "inside")
Flags = frozenset[str]
NONE: Flags = frozenset()

# Flags on the first word:  dual      a dual in I, U or e, which never merges (1.1.11)
#                           particle  a one-vowel particle or one in -o (1.1.14-15)
#                           r_final   its visarga stands for r: pitaH, a vocative (8.2.66)
#                           sah       the pronoun saH or ezaH (6.1.132); recognised by itself
# Flag on the second word:  has_A     it already begins with the joined prefix A: ehi = A + ihi (6.1.95)


class Edit(NamedTuple):
    """What a join changes: letters dropped on each side, and what stands between them."""
    drop_a: int
    mid: str
    drop_b: int
    rules: tuple[str, ...]


class Joined(NamedTuple):
    text: str
    rules: tuple[str, ...]
    at: int = 0                          # where the join sits in `text`: the position to give to `splits`


class Split(NamedTuple):
    left: str                            # both words in pause form
    right: str
    rules: tuple[str, ...]
    contexts: tuple[Context, ...]        # where this join is possible
    start: int                           # chunk[start:end] is what the join made of the two edges
    end: int
    flags: Flags = NONE                  # what the first word must be for this split to hold
    right_flags: Flags = NONE
    usual_spacing: bool = True           # False for ity Aha, te 'pi: right, but common print writes ityAha, te'pi

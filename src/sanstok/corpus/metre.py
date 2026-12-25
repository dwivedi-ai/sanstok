"""Is a line verse? DCS says so only for Vedic and epic chapters, so for the rest the syllables are counted.

A line scans when it is an anushtubh half (16 syllables with the fixed cadence), or its two halves repeat one
pattern of at least 11 syllables, or it is an arya half (30 or 27 morae cut into feet of four), or the line next to
it has the same pattern. Vaitaliya and rarer metres are missed: they end up as prose unless the chapter around them
is verse.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

_SYLLABLE = re.compile(r"([aAiIuUfFxXeEoO])([^aAiIuUfFxXeEoO]*)")
_FEET = {30: (4, 8, 12, 16, 20, 24, 28), 27: (4, 8, 12, 16, 20, 21, 25)}
VERSE_CHAPTER = 0.75


def weights(line: str) -> str:
    """One letter for each syllable, L light or G heavy."""
    joined = re.sub(r"[^A-Za-z~|]", "", line)
    return "".join(
        "G" if v not in "aiufx" or len(after) > 1 or after in ("M", "H") else "L" for v, after in _SYLLABLE.findall(joined)
    )


def _alone(w: str) -> bool:
    n, half = len(w), len(w) // 2
    if n in (16, 32):
        return all(w[i + 12:i + 15] == "LGL" for i in range(0, n, 16))
    if n >= 22 and n % 2 == 0 and w[1:half - 1] == w[half + 1:n - 1]:
        return True
    return _arya(w)


def _arya(w: str) -> bool:
    morae, seen = 0, set()
    for syllable in w[:-1] + "G":
        morae += 2 if syllable == "G" else 1
        seen.add(morae)
    return seen.issuperset(_FEET.get(morae, (0,)))


def scanning(lines: Sequence[str]) -> list[bool]:
    """For each line of a chapter: can it be read as verse?"""
    scans = [weights(line) for line in lines]
    alone = [_alone(w) for w in scans]

    def twin(i: int, j: int) -> bool:
        return 0 <= j < len(scans) and len(scans[i]) >= 11 and scans[i][1:-1] == scans[j][1:-1]

    return [alone[i] or twin(i, i - 1) or twin(i, i + 1) for i in range(len(scans))]


def verse_lines(lines: Sequence[str]) -> list[bool]:
    """In a chapter that mostly scans every line is verse; in prose only a run of two scanning lines is a quotation."""
    scans = scanning(lines)
    if not scans or sum(scans) / len(scans) >= VERSE_CHAPTER:
        return [True] * len(scans)
    return [
        ok and (i > 0 and scans[i - 1] or i + 1 < len(scans) and scans[i + 1]) for i, ok in enumerate(scans)
    ]

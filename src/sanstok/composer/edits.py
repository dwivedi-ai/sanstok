"""From new words back to the person's own text: which letters to replace, in the script and the joining style they use."""

from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

from .. import sandhi
from ..contracts import Edit, Script, Style
from ..text import render
from ..text.sounds import VOWELS
from .draft import Item


class Written(NamedTuple):
    edits: list[Edit]
    result: str


def spell(line: Sequence[Item], style: Style, script: Script) -> str:
    linked = sandhi.link([i.text for i in line], [i.flags for i in line], style)
    return render(linked.text, script)


def put_in(text: str, span: tuple[int, int], old: Sequence[Item], at: int, new: Item, style: Style, script: Script) -> Written | None:
    """Put `new` before the word number `at` of the sentence that fills text[span]. None if it cannot be done safely.

    The words beside it may have to change their last or first sound; every other letter stays as typed.
    """
    start, end = span
    before = text[start:end]
    line = [*old[:at], new, *old[at:]]
    if not old:
        put = spell([new], style, script)
        return Written([Edit(start=start, end=end, text=put)], put)
    if spell(old, style, script) != before:
        return _beside(before, start, old, at, new, style, script)
    after = spell(line, style, script)
    a, b = _changed(before, after)
    tail = len(before) - b
    return Written([Edit(start=start + a, end=start + b, text=after[a : len(after) - tail])], after)


def _changed(old: str, new: str) -> tuple[int, int]:
    """The stretch of `old` that differs, widened to whole words."""
    a = 0
    while a < min(len(old), len(new)) and old[a] == new[a]:
        a += 1
    b = 0
    while b < min(len(old), len(new)) - a and old[-1 - b] == new[-1 - b]:
        b += 1
    first, last = a, len(old) - b
    while first > 0 and not old[first - 1].isspace():
        first -= 1
    while last < len(old) and not old[last].isspace():
        last += 1
    return first, last


def _beside(before: str, start: int, old: Sequence[Item], at: int, new: Item, style: Style, script: Script) -> Written | None:
    """The person joins words in a way of their own. Put the word in with plain spaces, if its neighbours stand apart and unchanged."""
    words = before.split()
    if len(words) != len(old):
        return None
    near = [i for i in (at - 1, at) if 0 <= i < len(old)]
    if any(words[i] not in _plain(old[i], script) for i in near):
        return None
    before_consonant = at < len(old) and old[at].text[:1] not in VOWELS
    put = render(new.text[:-1] + "M", script) if new.text.endswith("m") and before_consonant else spell([new], style, script)
    place = 0
    for word in words[:at]:
        place = before.index(word, place) + len(word)
    piece, first = f" {put}" if at else f"{put} ", place
    if at and old[at - 1].text.endswith("m") and new.text[:1] in VOWELS:
        first -= len(words[at - 1])                           # pustakaM stood last or before a consonant; now pustakam Anayati (8.3.23)
        piece = render(old[at - 1].text, script) + piece
    result = before[:first] + piece + before[place:]
    return Written([Edit(start=start + first, end=start + place, text=piece)], result)


def _plain(item: Item, script: Script) -> set[str]:
    """The word as it stands alone, and with M for a final m."""
    shapes = {item.text, item.text[:-1] + "M" if item.text.endswith("m") else item.text}
    return {render(s, script) for s in shapes}

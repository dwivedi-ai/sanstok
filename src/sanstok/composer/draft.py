"""A sentence being changed: words are replaced, added or taken out, and the rest stays as the person wrote it."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from difflib import SequenceMatcher

from .. import sandhi
from ..contracts import Bi, Change, Features, Form, Reading, Style, sa
from ..text import align, render
from .parse import Seen
from .phrase import NONE

_STYLES: tuple[Style, ...] = ("lasting", "simple", "traditional")
_EMPTY = sa("")


@dataclass(frozen=True)
class Item:
    """A word or a punctuation mark. `key` finds the word again: number of the sentence, number of the word."""
    text: str
    flags: frozenset[str] = NONE
    key: tuple[int, int] | None = None
    place: float = 0.0                                       # order in the sentence, also for words put in later


def flags_for(text: str, f: Features | None, lemma: str) -> frozenset[str]:
    """What the joining rules must know about a word (1.1.11-12, 8.2.66)."""
    if f is None:
        return NONE
    found = set()
    if f.number == 2 and text[-1:] in ("I", "U", "e") or text == "amI":
        found.add("dual")
    if f.pos == "ind" and lemma.endswith("r"):
        found.add("r_final")
    if f.case == 8:
        found.add("vocative")
    return frozenset(found)


def items(reading: Reading, lines: Sequence[Sequence[Seen]]) -> list[Item] | None:
    """The whole text as words and marks in order; None when it holds something that is not Sanskrit."""
    placed: list[tuple[int, int, Item]] = []
    for number, line in enumerate(lines):
        for seen in line:
            if seen.analysis is None and not _legible(reading, seen):
                return None
            placed.append((seen.start, seen.index, Item(seen.text, flags_for(seen.text, seen.f, seen.lemma), (number, seen.index))))
    for token in reading.tokens:
        if token.kind == "punct":
            placed.append((token.start, -1, Item(align(token.text).slp1)))
        elif token.kind in ("other", "digit"):
            return None
    return [replace(item, place=float(n)) for n, (_, _, item) in enumerate(sorted(placed, key=lambda p: p[:2]))]


def _legible(reading: Reading, seen: Seen) -> bool:
    """A word we do not know may only be carried along if it comes out again as it was typed."""
    shapes = {seen.text, seen.text[:-1] + "M" if seen.text.endswith("m") else seen.text}
    return reading.text[seen.start : seen.end] in {render(s, reading.script) for s in shapes}


def style_of(text: str, line: Sequence[Item], usual: Style = "lasting") -> Style:
    """The way of joining the person uses: the one that gives their own text back, or comes nearest to it. Where the text
    fits several, as a short sentence often does, it is their `usual` one."""
    written = " ".join(align(text).slp1.split())

    def likeness(style: Style) -> float:
        joined = " ".join(_join(line, style).split())
        return 1.0 if joined == written else SequenceMatcher(None, joined, written, autojunk=False).ratio() - 0.001
    return max((usual, *_STYLES), key=likeness)


def _join(line: Sequence[Item], style: Style) -> str:
    return sandhi.link([i.text for i in line], [i.flags for i in line], style).text


class Draft:
    """Collects what happens to the words, with the reason for each."""

    def __init__(self, line: Sequence[Item]) -> None:
        self._line = list(line)
        self._changed: list[tuple[float, str, str, Bi]] = []

    def _at(self, seen: Seen, sentence: int = 0) -> int:
        return next(n for n, item in enumerate(self._line) if item.key == (sentence, seen.index))

    def changed(self, seen: Seen, sentence: int = 0) -> bool:
        return all(item.key != (sentence, seen.index) or item.text != seen.text for item in self._line)

    def put(self, seen: Seen, form: Form, why: Bi, sentence: int = 0, lemma: str = "") -> None:
        at, new = self._at(seen, sentence), form.text.slp1
        if new != self._line[at].text:
            self._changed.append((self._line[at].place, self._line[at].text, new, why))
        self._line[at] = replace(self._line[at], text=new, flags=flags_for(new, form.features, lemma or seen.lemma))

    def drop(self, seen: Seen, why: Bi, sentence: int = 0) -> None:
        at = self._at(seen, sentence)
        self._changed.append((self._line[at].place, self._line[at].text, "", why))
        del self._line[at]

    def add(self, form: Form, why: Bi, *, before: Seen | None = None, after: Seen | None = None, sentence: int = 0, lemma: str = "") -> None:
        """Put a word before or after another one, or at the end of the sentence."""
        if before is not None:
            at = self._at(before, sentence)
        elif after is not None:
            at = self._at(after, sentence) + 1
        else:
            at = max(n for n, item in enumerate(self._line) if item.key is not None) + 1
        left = self._line[at - 1].place if at else -1.0
        right = self._line[at].place if at < len(self._line) else left + 1.0
        place = (left + right) / 2
        self._line.insert(at, Item(form.text.slp1, flags_for(form.text.slp1, form.features, lemma), place=place))
        self._changed.append((place, "", form.text.slp1, why))

    def drop_marks_between(self, first: int, second: int) -> None:
        """Take out the full stop between two sentences."""
        end = max(n for n, i in enumerate(self._line) if i.key and i.key[0] == first)
        start = min(n for n, i in enumerate(self._line) if i.key and i.key[0] == second)
        del self._line[end + 1 : start]

    def end_with(self, mark: str) -> None:
        """Change a question mark to a full stop."""
        if self._line and self._line[-1].text == "?":
            self._line[-1] = Item(mark)

    @property
    def touched(self) -> bool:
        return bool(self._changed)

    def finish(self, style: Style, id: str, title: Bi, *, space: bool = False) -> Change:
        """The whole change; `space` says whether the person puts a space before a full stop."""
        changed = [(sa(old) if old else _EMPTY, sa(new) if new else _EMPTY, why) for _, old, new, why in sorted(self._changed, key=lambda c: c[0])]
        joined = _join(self._line, style)
        return Change(id=id, title=title, result=sa(joined if space else joined.replace(" .", ".")), changed=changed)

"""What a check found, before it becomes a `Diagnostic`, and how a correction is put into the text."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..contracts import Bi, Edit, Example, Level
from ..text import render, sounds
from .words import S, W


@dataclass(frozen=True, slots=True)
class Change:
    """Words `first` to `last` of the sentence are written anew as `forms`. No forms: they are taken out."""
    first: int
    last: int
    forms: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Repair:
    label: Bi
    changes: tuple[Change, ...]


@dataclass(slots=True)
class Finding:
    code: str
    level: Level
    at: int                                                  # index of the word it is about
    title: Bi
    hints: list[Bi]
    explain: Bi
    rules: tuple[str, ...]
    repairs: list[Repair] = field(default_factory=list)
    related: tuple[int, ...] = ()
    confidence: float = 0.9
    span: tuple[int, int] | None = None                      # when it is not a whole word: places in the text
    edits: list[tuple[Bi, list[Edit]]] = field(default_factory=list)   # corrections that are not whole words
    example: Example | None = None
    weight: int = 50                                         # the more specific finding goes first when two explain one mistake


def one(w: W, form: str) -> Change:
    return Change(w.i, w.i, (form,))


def written(forms: tuple[str, ...], following: str, script: str) -> str:
    """Words as they stand in a text, apart; only a final m becomes anusvara before a consonant."""
    out = []
    for n, form in enumerate(forms):
        after = forms[n + 1] if n + 1 < len(forms) else following
        if form.endswith("m") and after and after[0] in sounds.CONSONANTS:
            form = form[:-1] + "M"
        out.append(form)
    return " ".join(render(f, script) for f in out)


def edits_for(s: S, repair: Repair) -> list[Edit]:
    """The edits in the person's own text. Words written together with a changed word are written anew, apart."""
    new: dict[int, tuple[str, ...]] = {}
    for c in repair.changes:
        new[c.first] = c.forms
        for i in range(c.first + 1, c.last + 1):
            new[i] = ()
    groups: list[list[int]] = []
    for i in sorted(new):
        lo = hi = i
        while lo > 0 and (_touch(s, lo - 1) or _bent(s, lo - 1, new)):
            lo -= 1
        while hi + 1 < len(s.words) and _touch(s, hi):
            hi += 1
        if groups and lo <= groups[-1][-1] + 1 and (lo <= groups[-1][-1] or _only_space(s, groups[-1][-1], lo)):
            groups[-1] = list(range(groups[-1][0], max(hi, groups[-1][-1]) + 1))
        else:
            groups.append(list(range(lo, hi + 1)))
    out = []
    for group in groups:
        forms = tuple(f for i in group for f in (new[i] if i in new else (s.words[i].text,)))
        after = s.words[group[-1] + 1] if group[-1] + 1 < len(s.words) and not s.words[group[-1]].breaks else None
        start, end = s.words[group[0]].start, s.words[group[-1]].end
        text = written(forms, after.text if after else "", s.script)
        if not text:                                         # a word is taken out, and one space with it
            if start > s.start and s.text[start - 1].isspace():
                start -= 1
            elif end < len(s.text) and s.text[end].isspace():
                end += 1
        out.append(Edit(start=start, end=end, text=text))
    return out


def _touch(s: S, i: int) -> bool:
    """Words i and i+1 are written without a space."""
    return i + 1 < len(s.words) and s.words[i].end >= s.words[i + 1].start


def _only_space(s: S, i: int, j: int) -> bool:
    return s.text[s.words[i].end : s.words[j].start].isspace()


def _bent(s: S, i: int, new: dict[int, tuple[str, ...]]) -> bool:
    """Word i was changed by sandhi for the sake of the next one, whose first sound is now different."""
    if i in new or i + 1 not in new or s.words[i].breaks:
        return False
    first = next((f[0] for f in new[i + 1] if f), "")
    plain = written((s.words[i].text,), s.words[i + 1].text, s.script)
    if first != s.words[i + 1].text[:1] and s.words[i].text.endswith("m") and (first in sounds.CONSONANTS) != (s.words[i + 1].text[0] in sounds.CONSONANTS):
        return True                                          # vidyAlayaM gacCAmaH, vidyAlayam agacCAma
    return s.words[i].surface != plain and first != s.words[i + 1].text[:1]


def apply(text: str, edits: list[Edit]) -> str:
    for e in sorted(edits, key=lambda e: -e.start):
        text = text[: e.start] + e.text + text[e.end :]
    return text

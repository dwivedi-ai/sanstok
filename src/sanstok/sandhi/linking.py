"""Joining the words of a whole sentence, in one of three styles.

simple        Every word in pause form and apart. Only m becomes M before a consonant, and the small everyday pairs
              nAsti, nEva, taTApi, tatrEva, ko'pi, ityapi, ityAdi are written joined. (The Simple Standard Sanskrit
              guide of the Central Sanskrit University, p. 53; notes 09 section 1.)
lasting       The simple style, and also every rule for visarga: rAmo gacCati, rAmaSca, so'ham, sa gacCati. Vowels
              are not merged and stops are not changed, so each word can still be seen. (The "light" mode proposed
              in notes 02 section 8.) It is what `check` expects by default.
traditional   Every rule, everywhere in the sentence, as classical texts are printed.

In all three, joining stops at punctuation, after a word flagged "pause" and around one flagged "vocative", and a
dual or a particle that may not merge stays apart if it is flagged. Joining between words is the writer's choice in
prose and expected within a half-verse (notes 02 section 8); inside words and compounds it is never optional, which
is why this function takes finished words.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from typing import Literal, NamedTuple

from ..text.sounds import CONSONANTS, LETTERS, VOWELS
from .joining import all_edits, prepare
from .shapes import NONE, Edit, Flags

Style = Literal["lasting", "simple", "traditional"]

_WITH_API_EVA = frozenset("na taTA tatra iti atra yadi kaH kA kim".split())
_OPENING = frozenset("([{“‘\"")


class Joint(NamedTuple):
    """What happened between two neighbouring words."""
    left: int                            # index of the first word; the second is the next one
    start: int                           # text[start:end] holds the changed sounds
    end: int
    rules: tuple[str, ...]
    merged: bool                         # no space is left between the words
    others: tuple[str, ...] = ()         # the two words joined in the other permitted ways


class Linked(NamedTuple):
    text: str
    joints: list[Joint]
    spans: list[tuple[int, int]]         # where each given word stands; a merged sound belongs to both words


def link(words: Sequence[str], flags: Sequence[Collection[str] | None] | None = None, style: Style = "lasting") -> Linked:
    """Join finished words. `flags` runs parallel to `words`; punctuation marks are words of their own.

    Each junction is worked out from the original words, never from the result of the one before, so ta AgatAH does
    not close up further (notes 02 section 9).
    """
    marks = [frozenset(f or ()) for f in flags] if flags else [NONE] * len(words)
    if len(marks) != len(words):
        raise ValueError("flags must run parallel to words")
    text, joints, spans = "", [], []
    ready = [prepare(w, m) if _is_word(w) else (w, m) for w, m in zip(words, marks, strict=True)]
    fixed = 0                                                 # letters of the next word already used up
    for i, (word, known) in enumerate(ready):
        start = len(text)
        text += word[fixed:]
        if fixed:
            start = joints[-1].start
        spans.append((start, len(text)))
        fixed = 0
        if i + 1 == len(ready):
            break
        following, next_known = ready[i + 1]
        options = _options(word, following, known, next_known, style)
        if not options:
            text += _space(word, following)
            continue
        e = options[0]
        at = max(len(text) - e.drop_a, start)
        text = text[:at] + e.mid
        spans[-1] = (min(start, at), len(text.rstrip()) if e.drop_b else at + len(e.mid.rstrip()))
        fixed = min(e.drop_b, len(following))
        others = tuple(word[: len(word) - o.drop_a] + o.mid + following[o.drop_b :] for o in options[1:])
        joints.append(Joint(i, at, len(text), e.rules, not e.mid.endswith(" "), others))
    return Linked(text, joints, spans)


def _is_word(token: str) -> bool:
    return bool(token) and token[-1] in LETTERS and token[0] in LETTERS


def _space(word: str, following: str) -> str:
    if _is_word(word) and following in (",", ";", ":", "?", "!", ")", "]", "”", "’") or word in _OPENING:
        return ""
    return " "


def _options(a: str, b: str, flags: Flags, next_flags: Flags, style: Style) -> list[Edit]:
    """The permitted changes between two words, the one to use first; none when they simply stand apart."""
    if not (_is_word(a) and _is_word(b)) or "pause" in flags or "vocative" in flags | next_flags:
        return []
    if style == "traditional" or _everyday(a, b) or (a == "A" and b[0] in VOWELS and "particle" not in flags):
        return all_edits(a, b, "sentence", flags, next_flags & {"has_A"})
    if a[-1] == "m":
        return all_edits(a, b, "sentence", flags) if b[0] in CONSONANTS else []
    if a[-1] == "H" and style == "lasting":
        return all_edits(a, b, "sentence", flags)
    return []


def _everyday(a: str, b: str) -> bool:
    return (a in _WITH_API_EVA and b in ("api", "eva")) or (a == "na" and b == "asti") or (a == "iti" and b.startswith("Adi") or a == "iti" and b == "AdayaH")



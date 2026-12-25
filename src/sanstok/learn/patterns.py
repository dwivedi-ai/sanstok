"""The short notation for answers in content/lessons, spelled out.

    (a/b)   either one          [a]     may be left out        [a/b]   either one, or neither
    a_b     these words stay together, in this order
    |       in Devanagari the danda ends a sentence; in SLP1 it is a full stop

Brackets may stand inside each other. `_` and the full stop survive: the grader needs them.
"""

from __future__ import annotations

MOST = 2000                                        # more than this is a slip in the lesson, not a list of answers


class PatternError(ValueError):
    pass


def expand(pattern: str) -> list[str]:
    """Every sentence the pattern stands for, the first choice first."""
    texts, at = _sequence(pattern, 0, "")
    if at != len(pattern):
        raise PatternError(f"unexpected {pattern[at]!r} in {pattern!r}")
    return list(dict.fromkeys(tidy(t) for t in texts))


def tidy(text: str) -> str:
    """Single spaces, and no tie left hanging where a word was left out."""
    words = " ".join(text.split())
    while "__" in words:
        words = words.replace("__", "_")
    return " ".join(w.strip("_") for w in words.split(" ") if w.strip("_"))


def _sequence(text: str, at: int, end: str) -> tuple[list[str], int]:
    """Read up to one of the characters in `end`."""
    done = [""]
    while at < len(text) and text[at] not in end:
        c = text[at]
        if c == "(":
            choices, at = _choices(text, at + 1, ")")
        elif c == "[":
            choices, at = _choices(text, at + 1, "]")
            choices = [*choices, ""]
        elif c in ")]/":
            raise PatternError(f"unexpected {c!r} in {text!r}")
        else:
            choices, at = [c], at + 1
        if len(done) * len(choices) > MOST:
            raise PatternError(f"more than {MOST} answers in {text!r}")
        done = [a + b for a in done for b in choices]
    return done, at


def _choices(text: str, at: int, close: str) -> tuple[list[str], int]:
    out: list[str] = []
    while True:
        inner, at = _sequence(text, at, "/" + close)
        if at == len(text):
            raise PatternError(f"a bracket is never closed in {text!r}")
        out += inner
        at += 1
        if text[at - 1] == close:
            return out, at


def units(answer: str) -> list[list[list[str]]]:
    """An SLP1 answer as sentences > units > words. The units of a sentence may stand in any order."""
    sentences = []
    for sentence in answer.split("."):
        found = [[w for w in unit.split("_") if w] for unit in sentence.split()]
        if found := [u for u in found if u]:
            sentences.append(found)
    return sentences

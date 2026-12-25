"""Sentences whose verdict is known from elsewhere: lessons, rule cards, printed examples in the notes, pairs.txt."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from sanstok import learn, library
from sanstok.text import deva

HERE = Path(__file__).parent
NOTES = HERE.parents[1] / "docs" / "research_notes" / "How to write correct Sanskrit"


def typed(slp1: str) -> str:
    """A lesson's SLP1 as a person would type it."""
    return deva(re.sub(r"\s*\.\s*", " । ", slp1.replace("_", " ")).strip())


def plain(text: str) -> str:
    return re.sub(r"[ ।.]+", " ", text).strip()


def exercises() -> Iterator[tuple[str, learn.Exercise]]:
    for lesson in learn.lessons():
        for step in lesson.steps:
            if step.exercise:
                yield lesson.id, step.exercise
    for item in learn.placement().items:
        yield "placement", item.exercise


def answers(each: int) -> list[tuple[str, str]]:
    """Accepted answers that are Sanskrit sentences or words, at most `each` from one exercise."""
    out: dict[str, str] = {}
    for where, e in exercises():
        if e.kind in ("to_sanskrit", "fix", "order", "fill", "type_form"):
            for answer in e.answers[:each]:
                out.setdefault(typed(answer), where)
    return [(where, text) for text, where in out.items()]


def faults() -> list[tuple[str, str, set[str]]]:
    """(lesson, wrong sentence, its right answers) of every `fix` exercise."""
    return [(where, e.show.deva, {plain(typed(a)) for a in e.answers}) for where, e in exercises() if e.kind == "fix" and e.show]


def card_examples() -> tuple[list[str], list[str]]:
    right = [x.text.deva for rule in library.rules() for x in rule.examples]
    wrong = [x.text.deva for rule in library.rules() for x in rule.wrong]
    return right, wrong


def printed(note: str) -> list[str]:
    """Italic examples of two words or more in a note; `*\\*...*` marks a wrong one and is left out."""
    text = next(NOTES.glob(f"{note}_*.md")).read_text()
    out = []
    for m in re.finditer(r"(?<![*\\])\*(?!\*)((?:[^*\n]|\\\*)+?)(?<!\\)\*(?!\*)", text):
        x = m[1].strip()
        whole = len(x.split()) > 1 and re.search(r"[āīūṛṃḥṣṇṭḍśñ]", x)
        if whole and not x.startswith("\\*") and not re.search(r"[…=+/\[\]0-9→~<>(]|\.\.\.|[A-Z]{2}|\bor\b|\band\b|-$|^-| -|- ", x):
            out.append(x)
    return list(dict.fromkeys(out))


def pairs() -> list[tuple[str, str, str]]:
    rows = (line.split("|") for line in (HERE / "pairs.txt").read_text().splitlines() if line.strip() and line[0] != "#")
    return [(kind.strip(), wrong.strip(), right.strip()) for kind, wrong, right, _ in rows]

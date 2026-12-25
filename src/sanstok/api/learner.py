"""The state of the learner is one object that `learn` changes in place. Two requests at a time must not both hold it."""

from __future__ import annotations

import threading
from typing import Any

from ..contracts import Style
from . import settings
from .errors import note
from .parts import part

learner = threading.RLock()
_learn, _record = part("learn"), part("learn.record")
_WRITING_JOINS = "sandhi.write."                   # skills


def cards() -> dict[str, Any]:
    """Everything that comes back for practice, by card id: "word:gam.v1", "skill:case.2.s", "mistake:govern.gam"."""
    with learner:
        return dict(_record.state().cards)


def saved_words() -> list[str]:
    return [c.skill.removeprefix("word:") for c in cards().values() if c.origin == "word"]


def style_in_use(asked: Style | None = None) -> Style:
    """The way of joining words: as asked, else as in the settings. Someone who has not chosen sees words apart until they have
    learnt to join them: joined, "the girls sing" is बालिका गायन्ति, which looks like one girl to a beginner."""
    if chosen := asked or settings.load().style:
        return chosen
    try:
        return "lasting" if _knows_joins() else "simple"
    except Exception as problem:                   # without the lessons it is still possible to write
        note(problem)
        return "simple"


def _knows_joins() -> bool:
    teach = {i for i, plan in _learn.syllabus().items() if any(skill.startswith(_WRITING_JOINS) for skill in plan["skills"])}
    with learner:
        state = _record.state()
        return bool(teach) and all(i in state.lessons or i < state.start for i in teach)

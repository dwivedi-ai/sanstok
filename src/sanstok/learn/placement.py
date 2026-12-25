"""The check for someone who does not begin from nothing: content/lessons/placement.yaml."""

from __future__ import annotations

import re
from collections.abc import Mapping

from ..contracts import Bi, Exercise, Graded, Model
from . import record
from .grading import grade, verdict
from .loading import finish, lessons, raw

_OWN = ("stage", "tests", "retry", "ask", "scored", "minutes", "sample")


class Item(Model):
    exercise: Exercise
    stage: str = ""
    tests: Bi | None = None                        # what it is about; to be shown afterwards
    scored: bool = True
    minutes: int | None = None


class Placement(Model):
    title: Bi
    minutes: int
    intro: Bi
    marking: list[Bi]
    items: list[Item]
    levels: list[Bi]                               # how the free piece may look, best first: the learner picks one


class Suggestion(Model):
    lesson: str
    reason: Bi


def placement() -> Placement:
    plan = raw("placement.yaml")
    items = [Item(exercise=_exercise(i), stage=i.get("stage", ""), tests=i.get("tests"), scored=i.get("scored", True),
                  minutes=i.get("minutes")) for i in plan["items"]]
    return Placement(title=plan["title"], minutes=plan["minutes"], intro=plan["intro"], marking=plan["marking"], items=items,
                     levels=[r["free_text"] for r in plan["result"]])


def _exercise(item: dict, answers: list[str] | None = None) -> Exercise:
    given = {k: v for k, v in item.items() if k not in _OWN}
    return Exercise.model_validate(finish(given | {"answers": answers} if answers else given))


def grade_item(item_id: str, answer: str, lang: str = "hi") -> Graded:
    """As `grade`; but correct Sanskrit that goes round the point is answered with a request to write it the other way."""
    item = next(i for i in raw("placement.yaml")["items"] if i["id"] == item_id)
    graded = grade(_exercise(item), answer, lang)
    if item.get("retry") and verdict(graded) != "right" and verdict(grade(_exercise(item, item["retry"]), answer, lang)) in ("right", "also"):
        return Graded(correct=False, close=True, message=Bi.model_validate(item["ask"]))
    return graded


def suggest(results: Mapping[str, bool], level: int | None = None) -> Suggestion:
    """Where to begin. `results`: item id -> right or not; an item left blank is not right. `level`: which of
    `Placement.levels` the learner chose for the free piece, 0 the best. When the two disagree, the free piece counts."""
    rows = raw("placement.yaml")["result"]
    by_items = next(i for i, row in enumerate(rows) if _fits(row["when"], results))
    row = rows[by_items if level is None else level]
    start = _there(row["start"])
    if level is None or level == by_items:
        scored = [i["id"] for i in raw("placement.yaml")["items"] if i.get("scored", True)]
        right = sum(bool(results.get(i)) for i in scored)
        reason = Bi(hi=f"सही उत्तर: {len(scored)} में से {right}। इस हिसाब से पाठ {start} से शुरू करना ठीक रहेगा।",
                    en=f"Right answers: {right} of {len(scored)}. That points to lesson {start} as the place to begin.")
    else:
        reason = Bi(hi=f"अपने लेख के बारे में आपने कहा: {row['free_text']['hi']}। अलग-अलग वाक्यों से अधिक भरोसा पूरे लेख पर है, इसलिए पाठ {start}।",
                    en=f"Of your own piece you said: {row['free_text']['en']}. A whole piece tells more than single sentences, so lesson {start}.")
    return Suggestion(lesson=start, reason=reason)


def begin_at(lesson_id: str) -> None:
    """The learner accepts a starting point. Earlier lessons stay open."""
    record.add("placement", start=lesson_id)


def _fits(when: str, results: Mapping[str, bool]) -> bool:
    if when == "otherwise":
        return True
    m = re.fullmatch(r"(?:all|at least (\d+)) of (\d+)-(\d+)", when)
    if m is None:
        raise ValueError(f"placement.yaml: cannot read the condition {when!r}")
    low, high = int(m[2]), int(m[3])
    right = sum(bool(results.get(f"P-{i}")) for i in range(low, high + 1))
    return right >= (int(m[1]) if m[1] else high - low + 1)


def _there(lesson_id: str) -> str:
    """The lesson itself, or while it is not written yet the nearest one before it."""
    return max((x.id for x in lessons() if x.id <= lesson_id), default=lesson_id)

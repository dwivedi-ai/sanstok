"""Exercises as the screens get them: every option in both languages, and the answers left out.

In the lesson files an option is one string: "जाता है · goes", and for `match` "**गच्छति**|जाता है · goes".
"""

from __future__ import annotations

from ..contracts import Bi, Card, Exercise, Lesson, Model, Sa, Step
from ..learn import Item, Placement
from .shapes import GradeResult

BETWEEN = " · "


class Option(Model):
    """One option to pick, or one pair of `match`. Its number is its place in the list. Texts may hold **bold** Markdown."""
    left: Bi | None = None                         # match: the left half
    text: Bi                                       # match: the right half; shuffle these, but keep their numbers


class ExerciseCard(Exercise):
    options: list[Option] = []                     # type: ignore[assignment]
    answers: list[str] = []                        # always empty: ask /exercises/answer


class ShownAnswer(Model):
    """The answer in a form to show."""
    sanskrit: list[Sa] = []
    options: list[int] = []                        # for choose
    pairs: list[Option] = []                       # for match
    meanings: Bi | None = None                     # for a meaning
    explain: Bi | None = None


class LessonStep(Step):
    exercise: ExerciseCard | None = None


class LessonPage(Lesson):
    steps: list[LessonStep]                        # type: ignore[assignment]


class ReviewCard(Card):
    exercise: ExerciseCard


class ReviewList(Model):
    cards: list[ReviewCard]
    due: int                                       # how many wait today, these included
    done: bool                                     # nothing left for today
    message: Bi


class ReviewResult(GradeResult):
    card: ReviewCard | None                        # with its next date; None while the learner has to decide
    due: int


class PlacementItem(Item):
    exercise: ExerciseCard


class PlacementPage(Placement):
    items: list[PlacementItem]                     # type: ignore[assignment]


def both(text: str) -> Bi:
    """An option that is Sanskrit only, or has one language, is the same for everyone."""
    hi, _, en = text.partition(BETWEEN)
    return Bi(hi=hi.strip(), en=(en or hi).strip())


def options(exercise: Exercise) -> list[Option]:
    if exercise.kind != "match":
        return [Option(text=both(o)) for o in exercise.options]
    halves = (o.partition("|") for o in exercise.options)
    return [Option(left=both(left), text=both(right)) for left, _, right in halves]


def card(exercise: Exercise) -> ExerciseCard:
    return ExerciseCard(**dict(exercise) | {"options": options(exercise), "answers": []})


def lesson_page(lesson: Lesson) -> LessonPage:
    steps = [LessonStep(**dict(s) | {"exercise": s.exercise and card(s.exercise)}) for s in lesson.steps]
    return LessonPage(**dict(lesson) | {"steps": steps})


def review_card(found: Card) -> ReviewCard:
    return ReviewCard(**dict(found) | {"exercise": card(found.exercise)})


def placement_page(found: Placement) -> PlacementPage:
    return PlacementPage(**dict(found) | {"items": [PlacementItem(**dict(i) | {"exercise": card(i.exercise)}) for i in found.items]})

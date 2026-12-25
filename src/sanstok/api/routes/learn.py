"""Learn and Review: the course, lessons, exercises, practice, the placement check, and what comes back today."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import Query

from ...contracts import Bi, Exercise, Graded, Lesson, Progress
from ..describing import shown
from ..errors import ApiError, invalid, not_found
from ..exercises import (
    ExerciseCard, LessonPage, PlacementPage, ReviewList, ReviewResult, ShownAnswer, card, lesson_page, options, placement_page, review_card,
)
from ..learner import cards, learner
from ..parts import language, part
from ..shapes import (
    Course, GradeRequest, GradeResult, LessonCard, Outcome, PlacementAnswer, PlacementResults, ReviewAnswer, SettleRequest, SkillTopic,
    Stage, StartAt, StartHere,
)
from . import router

api = router("learn")
learn, loading = part("learn"), part("learn.loading")

_OUTCOME: dict[str, Outcome] = {"right": "right", "also": "right", "other": "right", "close": "nearly", "unsure": "you_decide", "unchecked": "saved"}
_NOT_COUNTED = ("unsure", "empty", "unchecked")


def _exercise(exercise_id: str) -> Exercise:
    found = learn.find(exercise_id)
    if found is None:                              # the program was started again since: today's cards are made anew, the same as before
        with learner:
            learn.due_cards()
        found = learn.find(exercise_id)
    if found is None:
        raise not_found("exercise", "यह अभ्यास अब नहीं है। सूची फिर से खोलिए।", "This exercise is not here any more. Open the list again.")
    return found


def _grade(call: Any, *args: Any) -> Graded:
    """A slip of the client, such as an option number that does not exist, is not a fault of the program."""
    try:
        return call(*args)
    except (IndexError, TypeError, ValueError):
        raise invalid("request.invalid", "यह उत्तर इस तरह के अभ्यास का नहीं है।", "This answer does not fit this kind of exercise.", ["answer"]) from None


def _result(graded: Graded) -> GradeResult:
    return GradeResult(graded=graded, outcome=_OUTCOME.get(graded.verdict, "not_yet"), recorded=False)


# ------------------------------------------------------------------ the course

@api.get("/lessons")
@language("learn")
def course_map(stage: Annotated[str | None, Query(pattern="^[A-E]$")] = None) -> Course:
    """The course in five stages: each lesson done, next, open, or still being written."""
    with learner:
        progress = learn.progress()
    written, done = {x.id for x in learn.lessons()}, set(progress.lessons_done)

    def state(lesson_id: str) -> str:
        return "done" if lesson_id in done else "next" if lesson_id == progress.next_lesson else "open" if lesson_id in written else "coming"

    stages = []
    for key, about in learn.stages().items():
        if stage in (None, key):
            own = [LessonCard(id=i, title=p["title"], goal=p["goal"], minutes=p["minutes"], skills=p["skills"], words=len(p["words"]), state=state(i))
                   for i, p in learn.syllabus().items() if i.startswith(key)]
            stages.append(Stage(id=key, title=about["title"], goal=about["goal"], done=sum(x.state == "done" for x in own), lessons=own))
    return Course(next_lesson=progress.next_lesson, stages=stages)


def _lesson(lesson_id: str) -> Lesson:
    found = learn.lesson(lesson_id)
    if found is None:
        raise not_found("lesson", "यह पाठ नहीं मिला।", "This lesson was not found.")
    return found


@api.get("/lessons/{lesson_id}")
@language("learn")
def get_lesson(lesson_id: str) -> LessonPage:
    """A lesson with all its steps. A step of kind `table` names an entry and a table: fetch it from /words/{entry}/tables/{table}
    with `only` as query (`?case=1&case=2&number=1`)."""
    return lesson_page(_lesson(lesson_id))


@api.post("/lessons/{lesson_id}/complete")
@language("learn")
def complete_lesson(lesson_id: str) -> Progress:
    """The lesson is done: its words and skills start coming back tomorrow. Sending it twice changes nothing."""
    _lesson(lesson_id)
    with learner:
        return learn.complete(lesson_id)


# ------------------------------------------------------------------ exercises

@api.post("/exercises/grade")
@language("learn")
def grade_exercise(asked: GradeRequest) -> GradeResult:
    """Mark an answer and count it toward the skills. `answer`: the text; for `choose` the number of the option; for `match` the
    numbers of the right halves in the order of the left ones; for `order` the list of words. On `you_decide` nothing is counted
    yet: show both answers, ask whether they mean the same, and send that to /exercises/settle."""
    exercise = _exercise(asked.exercise_id)
    return _recorded(exercise, _result(_grade(learn.grade, exercise, asked.answer, asked.lang)), asked.help, asked.record)


@api.post("/exercises/settle")
@language("learn")
def settle_exercise(asked: SettleRequest) -> GradeResult:
    """The learner has compared an uncertain answer with ours and decided."""
    exercise = _exercise(asked.exercise_id)
    return _recorded(exercise, _result(learn.settle(asked.graded, asked.same)), asked.help, True)


def _recorded(exercise: Exercise, result: GradeResult, help: int, record: bool) -> GradeResult:
    if record and result.graded.verdict not in _NOT_COUNTED:
        with learner:
            learn.record_answer(exercise, result.graded, help)
        result.recorded = True
    return result


@api.get("/exercises/answer")
@language("learn")
def show_answer(exercise_id: Annotated[str, Query(max_length=200)]) -> ShownAnswer:
    """Show me the answer."""
    exercise = _exercise(exercise_id)
    given = exercise.answers
    if exercise.kind == "choose":
        return ShownAnswer(options=[int(a) for a in given], explain=exercise.explain)
    if exercise.kind == "match":
        return ShownAnswer(pairs=options(exercise), explain=exercise.explain)
    if exercise.kind == "from_sanskrit":
        first = {lang: next((a[3:].strip() for a in given if a.startswith(f"{lang}:")), "") for lang in ("hi", "en")}
        return ShownAnswer(meanings=Bi(hi=first["hi"] or first["en"], en=first["en"] or first["hi"]), explain=exercise.explain)
    return ShownAnswer(sanskrit=[shown(a) for a in given[:3]], explain=exercise.explain)


@api.get("/drills/topics")
@language("learn")
def drill_topics() -> list[SkillTopic]:
    """Every topic one can practise, with its strength so far. For words, use `word:<entry id>` as the skill."""
    with learner:
        known = {s.id: s for s in learn.skills()}
    titles = loading.skill_titles()
    return [SkillTopic(id=i, title=titles[i], strength=known[i].strength if i in known else None, seen=known[i].seen if i in known else 0, fresh=learn.covered(i))
            for i in learn.topics()]


@api.get("/drills")
@language("learn")
def make_drill(skill: Annotated[str, Query(min_length=1, max_length=200)], n: Annotated[int, Query(ge=1, le=30)] = 10,
               level: Annotated[int | None, Query(ge=1, le=5)] = None) -> list[ExerciseCard]:
    """Fresh exercises on one topic, or on one word (`word:gam.v1`). Mark them with /exercises/grade; they are remembered until the
    program stops. The list may be shorter than `n`."""
    with learner:
        found = learn.drill(skill, n, level)
    if not found:
        raise not_found("skill", "इस विषय का अभ्यास अभी नहीं है।", "There is no practice for this topic yet.")
    return [card(e) for e in found]


# ------------------------------------------------------------------ placement

@api.get("/placement")
@language("learn")
def get_placement() -> PlacementPage:
    """The check for someone who already knows some Sanskrit. It can always be skipped."""
    return placement_page(learn.placement())


@api.post("/placement/grade")
@language("learn")
def grade_placement(asked: PlacementAnswer) -> GradeResult:
    """Mark one item. Nothing is recorded; keep the results and send them all to /placement/suggest."""
    if asked.item_id not in {i.exercise.id for i in learn.placement().items}:
        raise not_found("exercise", "यह प्रश्न इस जाँच में नहीं है।", "This question is not part of the check.")
    return _result(_grade(learn.grade_item, asked.item_id, asked.answer, asked.lang))


@api.post("/placement/suggest")
@language("learn")
def suggest_start(asked: PlacementResults) -> StartHere:
    """Where to begin, and why. `results`: item id -> right or not. `level`: which description of the free piece the learner chose."""
    if asked.level is not None and asked.level >= len(learn.placement().levels):
        raise invalid("request.invalid", "ऐसा कोई स्तर नहीं है।", "There is no such level.", ["level"])
    found = learn.suggest(asked.results, asked.level)
    return StartHere(lesson=found.lesson, reason=found.reason)


@api.post("/placement/begin")
@language("learn")
def begin_at(asked: StartAt) -> Progress:
    """The learner accepts a lesson as the place to begin. Earlier lessons stay open."""
    _lesson(asked.lesson)
    with learner:
        learn.begin_at(asked.lesson)
        return learn.progress()


# ------------------------------------------------------------------ review

_DONE = Bi(hi="आज का काम पूरा हुआ।", en="Done for today.")
_NOTHING = Bi(hi="आज दोहराने को कुछ नहीं है।", en="Nothing to review today.")


@api.get("/review")
@language("learn")
def review_today(n: Annotated[int, Query(ge=1, le=50)] = 5) -> ReviewList:
    """What comes back today, the most pressing first. Asking again gives the same cards. An empty list is a clear end."""
    with learner:
        due = learn.progress().due
        found = learn.due_cards(n) if due else []
        reviewed = bool(part("learn.record").state().reviewed)
    say = Bi(hi=f"आज के लिए {due} बचे हैं।", en=f"{due} left for today.") if found else _DONE if reviewed else _NOTHING
    return ReviewList(cards=[review_card(c) for c in found], due=due, done=not found, message=say)


@api.post("/review/{card_id}")
@language("learn")
def answer_card(card_id: str, asked: ReviewAnswer) -> ReviewResult:
    """Mark the answer to a card and plan its return. On `you_decide`, send the decision to /review/{card_id}/settle."""
    _card(card_id)
    exercise = _exercise(asked.exercise_id)
    return _reviewed(card_id, _result(_grade(learn.grade, exercise, asked.answer, asked.lang)), asked.help)


@api.post("/review/{card_id}/settle")
@language("learn")
def settle_card(card_id: str, asked: SettleRequest) -> ReviewResult:
    """The learner has compared an uncertain answer with ours and decided."""
    _card(card_id)
    return _reviewed(card_id, _result(learn.settle(asked.graded, asked.same)), asked.help)


def _card(card_id: str) -> Any:
    found = cards().get(card_id)
    if found is None:
        raise not_found("card", "यह कार्ड अब नहीं है।", "This card is not here any more.")
    return found


def _reviewed(card_id: str, result: GradeResult, help: int) -> ReviewResult:
    counted = result.graded.verdict not in _NOT_COUNTED
    with learner:
        if counted and _card(card_id).timing.due > part("learn.record").today():
            raise ApiError(409, "card.not_due", "यह कार्ड आज हो चुका है।", "This card is already done for today.")
        planned = learn.review(card_id, result.graded, help) if counted else None
        return ReviewResult(graded=result.graded, outcome=result.outcome, recorded=counted, card=planned and review_card(planned), due=learn.progress().due)

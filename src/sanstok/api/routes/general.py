"""Home, progress, settings, health and credits."""

from __future__ import annotations

from datetime import datetime, timedelta
from importlib.metadata import version
from typing import Any, Literal

from fastapi import Query

from ... import setup
from ...contracts import Bi, Model, Progress
from ...paths import user_dir
from .. import alone, places, settings
from ..credits import sources
from ..describing import Briefs
from ..learner import learner, saved_words
from ..parts import PartState, language, part, parts
from ..pieces import card
from ..settings import Settings, SettingsChange
from ..shapes import Home, NextStep, SourceCard, WordBrief
from . import router

api = router("general")
learn, writing = part("learn"), part("writing")
BETWEEN_SAMPLES = timedelta(days=14)
FIRST_SAMPLE_AFTER = 5                             # lessons: before that there is nothing to measure


# ------------------------------------------------------------------ health

class Health(Model):
    status: Literal["starting", "ready", "limited"]     # limited: something is missing or failed, the rest works
    message: Bi
    version: str
    parts: list[PartState]
    data: list[setup.ItemState]                    # what `sanstok setup` provides


@api.get("/health")
async def health() -> Health:
    """Answers at once, also while the program is still starting. Ask again every second until `status` is not "starting"."""
    states = parts.states()
    if any(p.state in ("missing", "failed") for p in states):
        status, say = "limited", Bi(hi="कुछ भाग अभी नहीं चल रहे। नीचे देखिए।", en="Some parts are not working. See below.")
    elif all(p.state == "ready" for p in states):
        status, say = "ready", Bi(hi="सब तैयार है।", en="Everything is ready.")
    else:
        status, say = "starting", Bi(hi="प्रोग्राम खुल रहा है।", en="The program is starting.")
    return Health(status=status, message=say, version=version("sanstok"), parts=states, data=setup.states())


# ------------------------------------------------------------------ settings

class SettingsPage(Model):
    settings: Settings
    folder: str                                    # where the writing is kept
    packages: str                                  # where finished packages go


def _page(chosen: Settings) -> SettingsPage:
    return SettingsPage(settings=chosen, folder=str(user_dir()), packages=chosen.export_folder or str(places.packages_dir()))


@api.get("/settings")
def get_settings() -> SettingsPage:
    """Language, letters, text size and the rest, and where the writing is kept."""
    return _page(settings.load())


@api.patch("/settings")
def change_settings(change: SettingsChange) -> SettingsPage:
    """Change some settings; the others stay. Set `started` when the first-start page is done. `style: null` leaves the way of
    joining words to the program again."""
    given = change.model_dump(exclude_unset=True)
    new = {name: value for name, value in given.items() if value is not None or name == "style"}
    if new.get("export_folder", "").strip():
        new["export_folder"] = str(places.export_folder(new["export_folder"]))
    return _page(settings.change(new))


# ------------------------------------------------------------------ home and progress

def _progress() -> tuple[Progress, list[Any]]:
    samples = alone.all_samples()
    with learner:
        found = learn.progress()
    return found.model_copy(update={"samples": [s.model_dump() for s in samples]}), samples


@api.get("/progress")
@language("learn", better_with=("checker",))
def get_progress() -> Progress:
    """Stage, lessons done, words known, skills with the weakest first, and the timed pieces for the three numbers over time.
    The `id` of a skill leads to practice: /drills?skill=..."""
    return _progress()[0]


class WordsPage(Model):
    known: list[WordBrief]                         # written right without help, and not faded since
    saved: list[WordBrief]                         # saved to practise


@api.get("/progress/words")
@language("learn", "dictionary")
def list_known_words(limit: int = Query(default=200, ge=1, le=1000)) -> WordsPage:
    """The words behind the number `words_known`, and the words the person saved."""
    with learner:
        known = sorted(learn.known_words())
    briefs = Briefs()
    return WordsPage(known=briefs.all(known[:limit]), saved=briefs.all(saved_words()[:limit]))


@api.get("/home")
@language("learn", better_with=("checker",))
def home() -> Home:
    """One clear next step, then the last piece, what is due for review, and whether it is time for a timed piece."""
    progress, samples = _progress()
    drafts = [p for p in writing.list_pieces() if p.status == "draft" and p.kind != "sample"]
    last = samples[-1].started if samples else None
    due = (datetime.now().astimezone() - datetime.fromisoformat(last) >= BETWEEN_SAMPLES) if last else len(progress.lessons_done) >= FIRST_SAMPLE_AFTER
    return Home(next_step=_next(progress, drafts), progress=progress, continue_piece=card(drafts[0]) if drafts else None, due=progress.due,
                sample_due=due, last_sample=last)


def _next(progress: Progress, drafts: list[Any]) -> NextStep:
    running = writing.running_sample()
    if running:
        return NextStep(kind="sample_running", target=running.piece_id, title=Bi(hi="लिखना जारी रखिए", en="Go on writing"),
                        say=Bi(hi="आपकी समयबद्ध रचना चल रही है।", en="Your timed piece is running."))
    if not (settings.load().started or progress.lessons_done or drafts):    # who has begun is not asked to begin
        return NextStep(kind="first_start", title=Bi(hi="शुरू करें", en="Begin"),
                        say=Bi(hi="भाषा चुनिए, फिर पाठ 1 या स्तर की जाँच।", en="Choose the language, then lesson 1 or the placement check."))
    if progress.due:
        return NextStep(kind="review", title=Bi(hi="पहले थोड़ा दोहराइए", en="First, a little review"),
                        say=Bi(hi=f"आज दोहराने को {progress.due} बातें हैं।", en=f"Items to review today: {progress.due}."))
    if progress.next_lesson:
        lesson = learn.lesson(progress.next_lesson)
        return NextStep(kind="lesson", target=lesson.id, title=lesson.title, say=lesson.goal)
    return NextStep(kind="write", target=drafts[0].id if drafts else None, title=Bi(hi="कुछ लिखिए", en="Write something"),
                    say=Bi(hi="सारे पाठ पूरे हो गए। अब लिखना ही सबसे अच्छा अभ्यास है।", en="All lessons are done. Writing is the best practice now."))


# ------------------------------------------------------------------ credits

@api.get("/sources")
def list_sources(id: str | None = Query(default=None, max_length=100)) -> list[SourceCard]:
    """The works behind words, rules, examples and data, with their licences. A `Source.id` anywhere in the answers is one of these ids."""
    return [s for s in sources() if id in (None, s.id)]

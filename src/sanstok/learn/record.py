"""The state of the learner, worked out from the journal: lessons done, skills, words, cards."""

from __future__ import annotations

import logging
import math
import threading
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

from . import journal, schedule
from .schedule import Timing

log = logging.getLogger(__name__)

# How strong a skill is: a mean of its results in which the recent ones count most, fading while it is not used.
FADE = 0.85                                        # weight of a result against the one after it
DOUBT = 1.0                                        # one unseen failure: a single success does not make a skill
HALF_LIFE = 7.0                                    # days until an unused skill has half its strength, after one good day
HALF_LIFE_GROWTH = 1.6                             # for each further day on which it went well
LONGEST_HALF_LIFE = 365.0
WORTH = {"right": 1.0, "also": 1.0, "close": 0.5, "wrong": 0.0}      # other verdicts say nothing about the skill
WITH_HELP = 0.6
RECOGNISED = 0.5                                   # choosing shows less than writing (Shintani and others 2013)
CHOOSING = ("choose", "match")
KNOWN = 0.35                                       # a word is known from this strength on, once written without help


@dataclass
class SkillState:
    total: float = 0.0
    weight: float = 0.0
    seen: int = 0
    alone: bool = False                            # written right at least once without help
    good_days: int = 0
    last_good: date | None = None
    last: date | None = None

    def add(self, worth: float, weight: float, day: date, alone: bool) -> None:
        self.total = self.total * FADE + worth * weight
        self.weight = self.weight * FADE + weight
        self.seen += 1
        self.last = max(day, self.last or day)
        self.alone |= alone
        if worth >= WITH_HELP and self.last_good != day:
            self.good_days += 1
            self.last_good = day

    def strength(self, today: date) -> float:
        if not self.seen or self.last is None:
            return 0.0
        half = min(LONGEST_HALF_LIFE, HALF_LIFE * HALF_LIFE_GROWTH ** max(0, self.good_days - 1))
        return round(self.total / (self.weight + DOUBT) * math.pow(2, -max(0, (today - self.last).days) / half), 3)


@dataclass
class CardState:
    id: str                                        # "skill:case.2.s", "word:gam.v1", "mistake:govern.gam"
    origin: str
    skill: str
    timing: Timing
    sentence: str = ""                             # of a mistake: what was written, and what it should be
    right: str = ""


@dataclass
class State:
    lessons: dict[str, date] = field(default_factory=dict)
    met: set[str] = field(default_factory=set)     # words of lessons done, and saved words
    skills: dict[str, SkillState] = field(default_factory=dict)
    cards: dict[str, CardState] = field(default_factory=dict)
    reviewed: dict[date, int] = field(default_factory=dict)
    started: dict[date, int] = field(default_factory=dict)      # cards seen for the first time, by day
    start: str = "A01"
    unreadable: int = 0

    # -------------------------------------------------- one event

    def apply(self, event: dict[str, Any]) -> None:
        handler = getattr(self, f"_on_{event['do']}", None)
        if handler:
            handler(event, datetime.fromisoformat(event["at"]).date())

    def _on_answer(self, e: dict[str, Any], day: date) -> None:
        self._practised(e, day)

    def _practised(self, e: dict[str, Any], day: date) -> None:
        worth = WORTH.get(e["verdict"])
        if worth is None:
            return
        helped, choosing = bool(e.get("help")), e.get("kind") in CHOOSING
        for skill in e.get("skills", []):
            self.skills.setdefault(skill, SkillState()).add(min(worth, WITH_HELP) if helped else worth, RECOGNISED if choosing else 1.0, day,
                                                            alone=worth == 1.0 and not helped and not choosing)

    def _on_lesson(self, e: dict[str, Any], day: date) -> None:
        lesson = _text(e, "lesson")
        if lesson in self.lessons:
            return
        self.lessons[lesson] = day
        self.met |= set(e.get("words", []))
        for i, skill in enumerate(e.get("cards", [])):
            card = skill if skill.startswith("word:") else f"skill:{skill}"
            self.cards.setdefault(card, CardState(card, "lesson", skill, schedule.new(day, i // schedule.NEW_A_DAY)))

    def _on_word(self, e: dict[str, Any], day: date) -> None:
        card = "word:" + _text(e, "word")
        if e.get("drop"):
            self.cards.pop(card, None)
            return
        self.met.add(e["word"])
        old = self.cards.get(card)
        if old is None or old.timing.seen == 0:    # a lesson word still waiting for its turn is wanted now
            self.cards[card] = CardState(card, "word", card, old.timing if old and old.origin == "word" else schedule.new(day))

    def _on_mistake(self, e: dict[str, Any], day: date) -> None:
        card = "mistake:" + _text(e, "skill")
        old = self.cards.get(card)
        timing = schedule.after(old.timing, "wrong", day) if old and old.timing.seen else schedule.new(day)
        self.cards[card] = CardState(card, "mistake", e["skill"], timing, e.get("sentence", ""), e.get("right", ""))

    def _on_review(self, e: dict[str, Any], day: date) -> None:
        self._practised(e, day)
        card = self.cards.get(e["card"])
        if card is None or e["verdict"] in schedule.IGNORED:
            return
        if card.timing.seen == 0:
            self.started[day] = self.started.get(day, 0) + 1
        self.reviewed[day] = self.reviewed.get(day, 0) + 1
        card.timing = schedule.after(card.timing, e["verdict"], day, bool(e.get("help")))

    def _on_placement(self, e: dict[str, Any], day: date) -> None:
        self.start = _text(e, "start")


def _text(event: dict[str, Any], key: str) -> str:
    if not isinstance(event[key], str):
        raise TypeError(key)
    return event[key]


_state = State()
_stamp: object = None
_lock = threading.RLock()


def state() -> State:
    """The present state. The journal is read again only when someone else has changed it."""
    global _state, _stamp
    with _lock:
        now = (str(journal.folder()), journal.stamp())
        if now != _stamp:
            _state, _stamp = _rebuilt(), now
        return _state


def _rebuilt() -> State:
    fresh = State()
    for event in journal.read():
        _apply(fresh, event)
    if fresh.unreadable:
        log.warning("%d lines of the learning journal could not be read and were passed over", fresh.unreadable)
    return fresh


def _apply(to: State, event: dict[str, Any] | None) -> None:
    """A line someone has mended by hand may lack a field: that line alone is passed over."""
    try:
        if event is None:
            raise ValueError
        to.apply(event)
    except (KeyError, ValueError, TypeError, AttributeError):
        to.unreadable += 1


def today() -> date:
    """Tests replace this."""
    return date.today()


def add(do: str, **what: Any) -> State:
    """Write down one thing the learner did."""
    global _stamp
    with _lock:
        current = state()
        _apply(current, journal.add(do, datetime.combine(today(), datetime.now().time()), **what))
        _stamp = (str(journal.folder()), journal.stamp())
        return current

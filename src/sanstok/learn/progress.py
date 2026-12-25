"""How far the learner is, what comes next, and what comes back today."""

from __future__ import annotations

import random
import re
from collections.abc import Iterable
from datetime import date

from ..contracts import Bi, Card, Diagnostic, Exercise, Graded, Progress, Skill
from . import drills, record, schedule, words
from .grading import verdict
from .loading import lesson, lessons, skill_titles
from .questions import made
from .record import CardState, State
from .scenes import Maker
from .typed import read


# ------------------------------------------------------------------ the overview

def progress() -> Progress:
    """`samples` is left empty: timed pieces belong to `sanstok.writing`, and the API adds them."""
    state, today = record.state(), record.today()
    following = next_lesson()
    return Progress(stage=following[0] if following else "E", lessons_done=sorted(state.lessons), next_lesson=following, due=len(_due(state, today)),
                    words_known=len(known_words()), skills=skills(), samples=[])


def next_lesson() -> str | None:
    """The first lesson not yet done, from where the learner began. Lessons before that point stay open to them."""
    state = record.state()
    return next((x.id for x in lessons() if x.id >= state.start and x.id not in state.lessons), None)


def skills() -> list[Skill]:
    """Every skill practised so far that can be practised more, the weakest first; words are counted apart, in `words_known`."""
    state, today, titles, topics = record.state(), record.today(), skill_titles(), set(drills.topics())
    out = [Skill(id=k, title=titles[k], strength=s.strength(today), seen=s.seen, last=s.last.isoformat() if s.last else None) for k,
           s in state.skills.items() if k in topics]
    return sorted(out, key=lambda s: (s.strength, s.id))


def known_words() -> set[str]:
    """Entry ids of the words written right without help, and not faded since."""
    today = record.today()
    return {k[5:] for k, s in record.state().skills.items() if k.startswith("word:") and s.alone and s.strength(today) >= record.KNOWN}


def met_words() -> set[str]:
    """Words of the lessons done, and words the learner has saved."""
    return set(record.state().met)


def drill(skill: str, n: int = 10, level: int | None = None) -> list[Exercise]:
    """Fresh exercises for a skill, from words the learner has met where possible. `level` is 1 to 5, stage A to E."""
    return drills.drill(skill, n, level or _level(), known=met_words())


def _level() -> int:
    return "ABCDE".index((next_lesson() or "E")[0]) + 1


# ------------------------------------------------------------------ what the learner does

def complete(lesson_id: str) -> Progress:
    """The lesson is done: its words and skills will come back from tomorrow on. Doing it again changes nothing."""
    done = lesson(lesson_id)
    if done is None:
        raise KeyError(lesson_id)
    if lesson_id not in record.state().lessons:
        asked = [k for k in [*done.skills, *(f"word:{w}" for w in done.words)] if drills.drill(k, 1, 3)]      # "write.day" cannot be asked on a card
        record.add("lesson", lesson=lesson_id, words=done.words, cards=asked)
    return progress()


def record_answer(exercise: Exercise, graded: Graded, help: int = 0) -> None:
    """Counts an answer toward its skills. `help` is the number of hints opened. The answer itself is not kept.
    An `unsure` answer counts once the learner has settled it."""
    found = verdict(graded)
    if found in schedule.IGNORED:
        return
    record.add("answer", exercise=exercise.id, kind=exercise.kind, verdict=found, help=help or None, skills=exercise.skills)
    if found == "wrong":
        for skill in _skills_of(graded.diagnostics) or [s for s in exercise.skills if not s.startswith("word:")][:1]:
            record.add("mistake", skill=skill)


def save_word(entry_id: str, drop: bool = False) -> None:
    """Keep a word to learn, or stop asking for it."""
    if words.entry(entry_id) is None:
        raise KeyError(entry_id)
    record.add("word", word=entry_id, drop=drop or None)


def record_mistake(diagnostic: Diagnostic, sentence: str) -> None:
    """A mistake the checker found in the learner's own writing. It comes back tomorrow as the same pattern in a new
    sentence, and after a week or more in the learner's own."""
    found = _skills_of([diagnostic])
    if found:
        record.add("mistake", skill=found[0], sentence=sentence, right=diagnostic.fixes[0].result if diagnostic.fixes else "")


# Diagnostic code or rule -> what to practise. The first that fits decides; rules say more than codes.
_RULES = {"2.3.12": "govern.gam", "case.goal": "govern.gam", "1.4.51": "govern.pracC", "2.3.19": "govern.saha", "1.4.32": "govern.dA",
          "2.3.16": "govern.namas", "1.4.33": "govern.ruc",
          "1.4.37": "govern.kruD", "2.3.32": "govern.words", "1.4.25": "hindi.se", "8.4.1": "script.natva", "8.4.2": "script.natva",
          "agree.adj-noun": "agree.adj",
          "agree.verb-subject": "agree.verb", "be.copula": "syntax.copula", "tense.augment": "tense.lan", "verb.pada": "verb.atmanepada",
          "hindi.ko": "hindi.ko", "hindi.ne": "hindi.ne",
          "script.visarga": "script.visarga", "script.anusvara": "script.anusvara", "2.3.18": "hindi.ne", "3.4.21": "krt.tva", "7.1.37": "krt.ya"}
_CODES = {"agree.adj": "agree.adj", "agree.verb": "agree.verb", "visarga": "script.visarga", "final-m": "script.anusvara", "natva": "script.natva",
          "augment": "tense.lan",
          "pada": "verb.atmanepada", "copula": "syntax.copula", "person": "agree.verb"}


def _skills_of(diagnostics: Iterable[Diagnostic]) -> list[str]:
    known, out = skill_titles(), []
    for d in diagnostics:
        names = [_RULES.get(r.id) or (f"{r.id}.s" if re.fullmatch(r"case\.[1-8]", r.id) else None) for r in d.rules]
        names += [next((skill for code, skill in _CODES.items() if code in d.code), None), d.code if d.code in known else None]
        out += [n for n in names if n in known][:1]
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ what comes back

def due_cards(n: int | None = None) -> list[Card]:
    """Today's cards, the most pressing first, never more than the day's limit. Asking twice gives the same ones."""
    state, today = record.state(), record.today()
    known, level = met_words(), _level()
    out = []
    for card in _due(state, today)[:n]:
        exercise = _exercise(card, level, known)
        if exercise:
            out.append(_shown(card, exercise))
    return out


def review(card_id: str, graded: Graded, help: int = 0) -> Card | None:
    """Note how a card went and say when it returns. None when the card is not there any more."""
    card = record.state().cards.get(card_id)
    if card is None:
        return None
    exercise = _exercise(card, _level(), met_words())
    state = record.add("review", card=card_id, verdict=verdict(graded), help=help or None, kind=exercise.kind if exercise else None,
                       skills=[card.skill])
    return _shown(state.cards[card_id], exercise) if exercise else None


def _due(state: State, today: date) -> list[CardState]:
    waiting = sorted((c for c in state.cards.values() if c.timing.due <= today),
                     key=lambda c: (*schedule.urgency(c.timing, c.origin, today), c.id))
    done, room = state.reviewed.get(today, 0), max(0, schedule.NEW_A_DAY - state.started.get(today, 0))
    saved = [c for c in waiting if c.timing.seen == 0 and c.origin == "word"]
    fresh = [c for c in waiting if c.timing.seen == 0 and c.origin == "lesson"]
    left = {c.id for c in (*saved[room:], *fresh)}  # a word saved today comes tomorrow, however long the queue of lesson words is
    first = [c for c in waiting if c.id not in left]
    allowed = max(room - len(saved), schedule.FILL - done - len(first), 0)
    return [*first, *[*saved[room:], *fresh][:allowed]][: max(0, schedule.DAILY - done)]


def _exercise(card: CardState, level: int, known: set[str]) -> Exercise | None:
    """The same all day; another one next time. Choosing comes first, writing after that."""
    if card.origin == "mistake" and card.sentence and card.right and card.timing.interval >= schedule.OWN_SENTENCE_AFTER and card.timing.seen % 2:
        return _own_sentence(card)
    found = drills.drill(card.skill, 1, level, known, seed=f"{card.id} {card.timing.seen} {card.timing.due}", first=card.timing.seen)
    return found[0] if found else None


def _own_sentence(card: CardState) -> Exercise:
    maker = Maker(random.Random(card.id + card.timing.due.isoformat()))
    say = Bi(hi="यह वाक्य आपने पहले लिखा था। अब इसे सुधारिए।", en="You wrote this sentence some time ago. Now put it right.")
    found = made(maker, "fix", say, [read(card.right).readings[0]], [card.skill], show=read(card.sentence).readings[0])
    return drills.keep(found)


def _shown(card: CardState, exercise: Exercise) -> Card:
    t = card.timing
    return Card(id=card.id, exercise=exercise, due=t.due.isoformat(), interval_days=round(t.interval, 1), ease=t.ease, lapses=t.lapses,
                origin=card.origin)

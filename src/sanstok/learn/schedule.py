"""When something comes back. All numbers of the scheme stand here.

Growing intervals: 1, 3, 7, 15, 34 days and so on, each about 2.2 times the last. What the evidence supports is spacing
as such: spaced practice beats massed practice, while growing and equal gaps did not differ reliably in second-language
studies (Kim and Webb 2022). Growing gaps are chosen because they keep the daily work small as the collection grows.
The factor itself is a sensible middle, not a finding.

- right, without help: the next gap grows. Someone who comes late and still knows it gets credit for half the extra wait.
- close, or with help: the same gap once more.
- wrong: back to tomorrow, and later gaps grow a little more slowly. The card is not thrown back to the very start:
  its next success takes it to a third of the gap it had reached.
- a break: nothing is marked down for being late, and no day asks for more than DAILY cards.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta

DAILY = 30                                         # cards a day at most, about ten minutes
NEW_A_DAY = 8                                      # of these, cards never seen before
FILL = 20                                          # on a light day, new cards may bring the total up to this
FIRST = 1.0                                        # days until the first return
SECOND = 3.0
EASE, EASIEST, HARDEST = 2.2, 2.6, 1.5             # the factor: at the start, at most, at least
EASE_RIGHT, EASE_CLOSE, EASE_WRONG = 0.02, -0.05, -0.2
KEPT_AFTER_LAPSE = 0.33
LONGEST = 365.0
OWN_SENTENCE_AFTER = 7.0                           # days: from then on a mistake may return in the learner's own sentence (Liu and Tang 2025)

GOOD = ("right", "also")
IGNORED = ("unsure", "empty", "unchecked")         # nothing is known yet: neither better nor worse


@dataclass(frozen=True)
class Timing:
    due: date
    interval: float = 0.0                          # 0 = never seen
    ease: float = EASE
    lapses: int = 0
    seen: int = 0
    last: date | None = None
    reached: float = 0.0                           # the gap before the last lapse


def new(today: date, wait: int = 0) -> Timing:
    """First met today, first asked tomorrow; `wait` spreads a lesson's cards over the following days."""
    return Timing(due=today + timedelta(days=int(FIRST) + wait))


def after(timing: Timing, verdict: str, today: date, helped: bool = False) -> Timing:
    if verdict in IGNORED:
        return timing
    if verdict == "wrong":
        return replace(_next(timing, FIRST, EASE_WRONG, today), lapses=timing.lapses + 1, reached=max(timing.interval, timing.reached))
    if verdict not in GOOD or helped:              # close, right in another form, or with a hint
        return _next(timing, max(timing.interval, FIRST), EASE_CLOSE, today)
    if timing.reached:
        grown = max(SECOND, timing.reached * KEPT_AFTER_LAPSE)
    elif timing.interval < SECOND:
        grown = SECOND if timing.last != today else max(timing.interval, FIRST)
    else:
        waited = (today - timing.last).days if timing.last else 0
        late = max(0.0, waited - timing.interval)
        grown = max(timing.interval, (min(waited, timing.interval) + late / 2) * timing.ease)
    return replace(_next(timing, grown, EASE_RIGHT, today), reached=0.0)


def _next(timing: Timing, days: float, ease: float, today: date) -> Timing:
    days = min(days, LONGEST)
    return replace(timing, due=today + timedelta(days=max(1, round(days))), interval=days, seen=timing.seen + 1, last=today,
                   ease=round(min(EASIEST, max(HARDEST, timing.ease + ease)), 2))


def urgency(timing: Timing, origin: str, today: date) -> tuple[int, float]:
    """Sorts the cards that are due: own mistakes, words the learner has just asked for, then what is most overdue for
    its gap, then new cards."""
    if origin == "mistake":
        return 0, float(-(today - timing.due).days)
    if timing.interval == 0:
        return 1 if origin == "word" else 3, float(-(today - timing.due).days)
    return 2, -((today - timing.due).days + 1) / timing.interval

"""The parts of the program behind the API: opened in the background after start, used from two threads of their own.

The parts are ordinary Python. Some need a second to open their data, and a part may be missing or broken; neither may
stop the others. So a route names the parts it needs:

    checker = part("checker")                      # nothing is imported yet

    @language("checker")
    def check(...): return checker.check(text)     # waits until the checker is open, then runs beside the server

Two threads, kept for good: the database connections belong to a thread, Python runs one computation at a time anyway,
and a person waits for one answer at a time. Saving a text never goes through them, so it never waits for a long check.
"""

from __future__ import annotations

import asyncio
import contextlib
import functools
import gc
import logging
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from importlib import import_module
from typing import Any, Literal

from ..contracts import Bi, Model
from ..paths import MissingData
from .errors import SETUP, PartUnavailable, note

log = logging.getLogger("sanstok.api")

THREADS = 2
TRY_AGAIN_AFTER = 3.0                              # seconds before a part that did not open is tried again
State = Literal["waiting", "opening", "ready", "missing", "failed"]


class _Lazy:
    """A module that is imported on first use. Whatever it cannot give is reported as an unavailable part."""

    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, wanted: str) -> Any:
        try:
            module = import_module(f"sanstok.{self._name}")
        except MissingData:
            raise
        except Exception as problem:
            note(problem)
            raise PartUnavailable(self._name) from None
        try:
            return getattr(module, wanted)
        except AttributeError:
            raise PartUnavailable(self._name) from None


@functools.cache
def part(name: str) -> Any:
    return _Lazy(name)


# ------------------------------------------------------------------ what to do first in each part

def _first(name: str, otherwise: Callable[[Any], Any]) -> Callable[[], None]:
    """The part's own `warm` where it has one, else a first question that opens what later ones need."""
    def opening() -> None:
        module = part(name)
        try:
            warm = module.warm
        except PartUnavailable:
            import_module(f"sanstok.{name}")       # raises again if the part itself is what is missing
            otherwise(module)
        else:
            warm()
    return opening


def _library(library: Any) -> None:
    library.rules(), library.false_friends(), library.passages()
    library.sayings("a"), library.idioms("a"), library.maxims("a")


def _forms(forms: Any) -> None:
    from ..contracts import Entry, Features, VerbSpec, sa
    entry = Entry(id="gam.v1", lemma=sa("gam"), pos="v", verb=VerbSpec(root="gam", gana=1, prefixes=[]), senses=[])
    forms.family(entry, upto=3, tables=False)
    forms.explain(entry, Features(pos="v", lakara="lan", person=3, number=1, voice="active", pada="P"))


def _learn(learn: Any) -> None:
    learn.lessons()
    learn.drill("case.2.s", 1)
    for skill in part("learn.loading").skill_titles():
        learn.covered(skill)


_SENTENCE = "रामः वनं गच्छति।"

# In this order: what the first screen needs comes first.
OPENING: dict[str, tuple[Bi, Callable[[], None]]] = {
    "text": (Bi(hi="लिपियाँ", en="Scripts"), _first("text", lambda m: m.readings("namaste"))),
    "writing": (Bi(hi="आपकी रचनाएँ", en="Your writing"), _first("writing", lambda m: (m.templates(), m.licences()))),
    "library": (Bi(hi="नियम और पाठ", en="Rules and texts"), _first("library", _library)),
    "dictionary": (Bi(hi="शब्दकोश", en="Dictionary"), _first("dictionary", lambda m: m.get("gam.v1"))),
    "forms": (Bi(hi="शब्दों के रूप", en="Word forms"), _first("forms", _forms)),
    "learn": (Bi(hi="पाठ और अभ्यास", en="Lessons and practice"), _first("learn", _learn)),
    "corpus": (Bi(hi="पुराने ग्रंथों के उदाहरण", en="Examples from old texts"), _first("corpus", lambda m: m.examples("gam", limit=1))),
    "reader": (Bi(hi="पाठ को पढ़ने वाला भाग", en="Reading a text"), _first("reader", lambda m: m.read(_SENTENCE))),
    "composer": (Bi(hi="वाक्य बनाने वाला भाग", en="Making sentences"), _first("composer", lambda m: m.changes(_SENTENCE))),
    "checker": (Bi(hi="जाँच", en="Checking"), _first("checker", lambda m: (m.check(_SENTENCE), m.check("अहं गच्छति।")))),
}

_SAY: dict[State, Bi] = {
    "waiting": Bi(hi="अभी खुलना बाकी है", en="not opened yet"),
    "opening": Bi(hi="खुल रहा है", en="opening"),
    "ready": Bi(hi="तैयार", en="ready"),
    "missing": Bi(hi=f"डेटा नहीं है। चलाइए: {SETUP}", en=f"its data is missing. Run: {SETUP}"),
    "failed": Bi(hi="अभी काम नहीं कर रहा", en="not working at the moment"),
}


class PartState(Model):
    name: str
    title: Bi
    state: State
    message: Bi
    seconds: float | None = None                   # how long it took to open


@dataclass
class _Part:
    state: State = "waiting"
    seconds: float | None = None
    tried: float = 0.0
    problem: Exception | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


class Parts:
    """What is open. Changed only on the event loop, so it needs no lock of its own."""

    def __init__(self) -> None:
        self._parts = {name: _Part() for name in OPENING}
        self._pool: ThreadPoolExecutor | None = None
        self._opening: asyncio.Task[None] | None = None

    # -------------------------------------------------- life

    def start(self, open_all: bool = True) -> None:
        self._pool = ThreadPoolExecutor(THREADS, "sanstok-language")
        for one in self._parts.values():
            one.lock = asyncio.Lock()              # a lock belongs to one event loop
        if open_all:
            self._opening = asyncio.create_task(self._open_all())

    async def stop(self) -> None:
        if self._opening:
            self._opening.cancel()
            await asyncio.gather(self._opening, return_exceptions=True)
            self._opening = None
        if self._pool:
            self._pool.shutdown(wait=False, cancel_futures=True)
            self._pool = None

    def forget(self) -> None:
        """Everything counts as unopened again. Tests use this after they have moved the data."""
        self._parts = {name: _Part() for name in OPENING}

    async def _open_all(self) -> None:
        for name in OPENING:
            try:
                await self.ready(name)
            except Exception:                      # its state says so; the next part may still work
                continue
        _spare_the_collector()

    # -------------------------------------------------- use

    async def run(self, call: Callable[..., Any], *args: Any, **named: Any) -> Any:
        if self._pool is None:                     # without the start-up of the server
            self.start(open_all=False)
        return await asyncio.get_running_loop().run_in_executor(self._pool, functools.partial(call, *args, **named))

    async def ready(self, name: str) -> None:
        """Wait until the part is open. Raises what kept it from opening."""
        one = self._parts[name]
        async with one.lock:
            if one.state == "ready":
                return
            if one.problem and time.monotonic() - one.tried < TRY_AGAIN_AFTER:
                raise one.problem.with_traceback(None)
            one.state, one.problem, start = "opening", None, time.monotonic()
            try:
                await self.run(OPENING[name][1])
                one.state = "ready"
            except MissingData as problem:
                one.state, one.problem = "missing", problem
            except PartUnavailable as problem:
                one.state, one.problem = "failed", problem
            except asyncio.CancelledError:
                one.state = "waiting"
                raise
            except Exception as problem:
                note(problem)
                one.state, one.problem = "failed", PartUnavailable(name)
            one.tried = time.monotonic()
            one.seconds = round(one.tried - start, 2)
            if one.problem:
                raise one.problem.with_traceback(None)

    def states(self) -> list[PartState]:
        return [PartState(name=name, title=OPENING[name][0], state=one.state, message=_SAY[one.state], seconds=one.seconds)
                for name, one in self._parts.items()]


def _spare_the_collector() -> None:
    """What is open now stays for good, and so do the forms remembered later. Python's collector walked through all of it again
    and again, which held up single answers by 0.2 to 0.4 seconds; now it skips the first and looks at the rest seldom."""
    gc.collect()
    gc.freeze()
    gc.set_threshold(20_000, 10, 50)


parts = Parts()


def language(*needs: str, better_with: tuple[str, ...] = ()) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """For a route that asks about language: wait for the parts it needs, then run it on a language thread.
    It can do without those in `better_with`, but waits for them too, so that no part is opened twice."""
    def wrap(call: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(call)
        async def route(*args: Any, **named: Any) -> Any:
            for name in needs:
                await parts.ready(name)
            for name in better_with:
                with contextlib.suppress(Exception):
                    await parts.ready(name)
            return await parts.run(call, *args, **named)
        return route
    return wrap

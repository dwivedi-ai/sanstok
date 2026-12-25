"""content/lessons as `contracts.Lesson`.

A lesson file is read again when it changes. One that cannot be read is left out and named in `problems()`; if an
earlier version of it was good, that one stays in use, so a file being edited never takes the course down.
"""

from __future__ import annotations

import copy
import logging
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError
from vidyut.lipi import Scheme, transliterate

from ..contracts import Bi, Exercise, Lesson, sa
from ..paths import content_dir
from .patterns import PatternError, expand

log = logging.getLogger(__name__)

IN_WORDS = {"from_sanskrit"}                       # answers are Hindi or English, marked hi: / en:
BY_INDEX = {"choose", "match"}                     # answers are option numbers
_LESSON = re.compile(r"[A-E]\d\d")
_Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
_PLAN = {"id", "title", "goal", "minutes", "needs", "words", "skills"}


@dataclass(frozen=True)
class Problem:
    """Something wrong in a lesson file, for whoever writes it."""
    file: str
    place: str                                     # an exercise id, or empty
    message: str


class LessonError(ValueError):
    def __init__(self, place: str, message: str):
        super().__init__(message)
        self.place = place


@dataclass
class _State:
    stamps: dict[str, tuple[int, int]] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)
    lessons: dict[str, Lesson] = field(default_factory=dict)
    exercises: dict[str, Exercise] = field(default_factory=dict)
    problems: dict[str, list[Problem]] = field(default_factory=dict)
    version: int = 0


_state = _State()
_lock = threading.RLock()


def folder() -> Path:
    return content_dir() / "lessons"


def slp1(deva: str) -> str:
    return transliterate(deva, Scheme.Devanagari, Scheme.Slp1)


# ------------------------------------------------------------------ what others call

def lessons(stage: str | None = None) -> list[Lesson]:
    """The lessons written so far, in course order."""
    found = _fresh().lessons
    return [found[i] for i in sorted(found) if stage is None or found[i].stage == stage]


def lesson(id: str) -> Lesson | None:
    return _fresh().lessons.get(id)


def exercise(id: str) -> Exercise | None:
    """An exercise of a lesson by its id."""
    return _fresh().exercises.get(id)


def problems() -> list[Problem]:
    """Every lesson file that could not be used, with the place and the reason."""
    return [p for found in _fresh().problems.values() for p in found]


def syllabus() -> dict[str, dict[str, Any]]:
    """The plan of the whole course, also of lessons not written yet."""
    return _fresh().raw.get("plan", {})


def stages() -> dict[str, dict[str, Any]]:
    return _maps(_fresh(), "syllabus.yaml", "stages", dict)


def skill_titles() -> dict[str, Bi]:
    return _fresh().raw.get("titles", {})


def version() -> int:
    """Grows whenever a file changed; caches elsewhere can depend on it."""
    return _fresh().version


def raw(name: str) -> Any:
    """The plain content of a YAML file in content/lessons."""
    return _fresh().raw.get(name)


# ------------------------------------------------------------------ reading

def _fresh() -> _State:
    global _state
    with _lock:
        here = folder()
        stamps = {}
        for path in here.glob("*.yaml"):
            try:
                stat = path.stat()
            except OSError:                        # removed this very moment
                continue
            stamps[str(path)] = (stat.st_mtime_ns, stat.st_size)
        if stamps == _state.stamps:
            return _state
        same_place = {str(Path(p).parent) for p in _state.stamps} <= {str(here)}
        old = _state if same_place else _State()
        _state = _reload(old, stamps)
        return _state


def _reload(old: _State, stamps: dict[str, tuple[int, int]]) -> _State:
    new = _State(stamps=stamps, version=_state.version + 1)
    changed = {Path(p).name for p, s in stamps.items() if old.stamps.get(p) != s}
    paths = [Path(p) for p in sorted(stamps)]
    for path in paths:
        if not _LESSON.fullmatch(path.stem):
            try:
                new.raw[path.name] = _yaml(path)
            except LessonError as error:
                new.problems[path.name] = [Problem(path.name, "", str(error))]
                new.raw[path.name] = old.raw.get(path.name)
    _plan(new)
    for path in paths:
        if _LESSON.fullmatch(path.stem):
            _one(new, old, path, bool(changed & {path.name, "syllabus.yaml"}))
    for one in new.lessons.values():
        new.exercises.update((s.exercise.id, s.exercise) for s in one.steps if s.exercise)
    for p in (p for name, found in new.problems.items() if name in changed for p in found):
        log.warning("lesson file %s %s: %s", p.file, p.place, p.message)
    return new


def _yaml(path: Path) -> Any:
    try:
        return yaml.load(path.read_text(encoding="utf-8"), _Loader)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise LessonError("", f"not readable as YAML: {_one_line(error)}") from None


def _plan(state: _State) -> None:
    plan, titles, bad = {}, {}, state.problems
    for entry in _maps(state, "syllabus.yaml", "lessons", list):
        if isinstance(entry, dict) and _LESSON.fullmatch(str(entry.get("id"))) and _PLAN <= set(entry):
            plan[entry["id"]] = entry
        else:
            place = str(entry.get("id", "")) if isinstance(entry, dict) else ""
            bad.setdefault("syllabus.yaml", []).append(Problem("syllabus.yaml", place, "an entry is incomplete"))
    for name, title in _maps(state, "skills.yaml", "skills", dict).items():
        try:
            titles[name] = Bi.model_validate(title)
        except ValidationError:
            bad.setdefault("skills.yaml", []).append(Problem("skills.yaml", str(name), "needs hi and en"))
    state.raw["plan"], state.raw["titles"] = plan, titles


def _maps(state: _State, name: str, key: str, kind: type) -> Any:
    found = state.raw.get(name)
    value = found.get(key) if isinstance(found, dict) else None
    return value if isinstance(value, kind) else kind()


def _one(new: _State, old: _State, path: Path, changed: bool) -> None:
    lid, name = path.stem, path.name
    if lid in old.lessons:                         # also the fallback when the new version is broken
        new.lessons[lid] = old.lessons[lid]
    if not changed:
        if name in old.problems:
            new.problems[name] = old.problems[name]
        return
    try:
        new.lessons[lid] = build(_yaml(path), new.raw["plan"], lid)
    except LessonError as error:
        new.problems[name] = [Problem(name, error.place, str(error))]
    except Exception as error:                     # whatever a half-written file holds, the other lessons go on
        new.problems[name] = [Problem(name, "", f"{type(error).__name__}: {_one_line(error)}")]


def _one_line(error: Exception) -> str:
    return " ".join(str(error).split())[:300]


# ------------------------------------------------------------------ building

def build(raw: Any, plan: dict[str, dict[str, Any]], lid: str) -> Lesson:
    """A lesson file holds id and steps; title, goal, words and so on come from the syllabus."""
    if not isinstance(raw, dict) or not isinstance(raw.get("steps"), list):
        raise LessonError("", "needs an id and steps")
    if raw.get("id") != lid:
        raise LessonError("", f"the id is {raw.get('id')!r}, the file name says {lid}")
    if lid not in plan:
        raise LessonError("", "not in the syllabus")
    about = {k: v for k, v in plan[lid].items() if k in _PLAN}
    steps = [_step(copy.deepcopy(s), i) for i, s in enumerate(raw["steps"], 1)]
    ids = [s["exercise"]["id"] for s in steps if s.get("exercise")]
    if twice := {i for i in ids if ids.count(i) > 1}:
        raise LessonError(sorted(twice)[0], "this exercise id is used twice")
    try:
        return Lesson.model_validate(about | {k: v for k, v in raw.items() if k != "id"} | {"stage": lid[0], "order": int(lid[1:]), "steps": steps})
    except ValidationError as error:
        first = error.errors()[0]
        where = first["loc"]
        step = steps[where[1]] if len(where) > 1 and where[0] == "steps" and isinstance(where[1], int) else {}
        place = (step.get("exercise") or {}).get("id", "") if isinstance(step, dict) else ""
        raise LessonError(str(place), f"{'.'.join(map(str, where))}: {first['msg']}") from None


def _step(step: Any, number: int) -> dict[str, Any]:
    if not isinstance(step, dict):
        raise LessonError("", f"step {number} is not a map")
    if example := step.get("example"):
        example["text"] = sa(slp1(example["text"]))
    if step.get("exercise"):
        step["exercise"] = finish(step["exercise"])
    return step


def finish(ex: dict[str, Any]) -> dict[str, Any]:
    """An exercise as typed by the writer -> the fields of `contracts.Exercise`."""
    ex, place, kind = dict(ex), str(ex.get("id", "")), ex.get("kind")
    answers = [str(a) for a in ex.get("answers") or []]
    options = ex.get("options") or []
    if ex.get("show"):
        ex["show"] = sa(slp1(ex["show"]))
    if isinstance(ex.get("source"), str):
        ex["source"] = {"id": ex["source"]}
    if kind == "free_write":
        return ex | {"answers": []}
    if not answers:
        raise LessonError(place, "no answers")
    if kind in BY_INDEX:
        if any(not a.isdigit() or int(a) >= len(options) for a in answers):
            raise LessonError(place, "an answer number points to no option")
        if kind == "match" and any(str(o).count("|") != 1 for o in options):
            raise LessonError(place, "each option of a match needs exactly one |")
    elif kind in IN_WORDS:
        if any(not a.startswith(("hi:", "en:")) for a in answers):
            raise LessonError(place, "a meaning must start with hi: or en:")
    else:
        try:
            answers = [slp1(a) for p in answers for a in expand(p)]
        except PatternError as error:
            raise LessonError(place, str(error)) from None
    return ex | {"answers": list(dict.fromkeys(answers))}

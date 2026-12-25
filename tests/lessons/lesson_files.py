"""How the YAML of content/lessons becomes `contracts.Lesson`. The reference for the README in that folder."""

from __future__ import annotations

import copy
import re
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path

import yaml
from vidyut.lipi import Scheme, transliterate

from sanstok.contracts import Lesson, sa
from sanstok.paths import content_dir

FOLDER = content_dir() / "lessons"
IN_WORDS = {"from_sanskrit"}                      # answers are Hindi or English, marked hi: / en:
BY_INDEX = {"choose", "match"}                    # answers are option numbers


def slp1(deva: str) -> str:
    return transliterate(deva, Scheme.Devanagari, Scheme.Slp1)


def expand(pattern: str) -> list[str]:
    """(a/b) = either, [a] = may be left out, [a/b] = either or neither. Gives every sentence the pattern stands for."""
    parts: list[list[str]] = []
    for bit in re.findall(r"\([^()]*\)|\[[^\[\]]*\]|[^()\[\]]+", pattern):
        if bit[0] == "(":
            parts.append(bit[1:-1].split("/"))
        elif bit[0] == "[":
            parts.append([*bit[1:-1].split("/"), ""])
        else:
            parts.append([bit])
    return list(dict.fromkeys(_tidy("".join(p)) for p in product(*parts)))


def _tidy(text: str) -> str:
    """Single spaces, and no `_` left over where a word was left out."""
    return " ".join(re.sub("__+", "_", w).strip("_") for w in text.split() if w.strip("_"))


def build(raw: dict) -> Lesson:
    """A lesson file holds id and steps; title, goal, words and so on come from the syllabus."""
    plan = dict(syllabus()[raw["id"]])
    plan.pop("writer")
    raw = plan | {"stage": raw["id"][0], "order": int(raw["id"][1:])} | copy.deepcopy(raw)
    for step in raw["steps"]:
        if ex := step.get("example"):
            ex["text"] = sa(slp1(ex["text"]))
        if ex := step.get("exercise"):
            finish(ex)
    return Lesson.model_validate(raw)


def finish(ex: dict) -> None:
    if ex.get("show"):
        ex["show"] = sa(slp1(ex["show"]))
    if ex["kind"] not in BY_INDEX | IN_WORDS:
        ex["answers"] = [slp1(a) for p in ex.get("answers", []) for a in expand(p)]


def read(path: Path) -> dict:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))


@lru_cache
def syllabus() -> dict[str, dict]:
    return {entry["id"]: entry for entry in read(FOLDER / "syllabus.yaml")["lessons"]}


def lesson_paths() -> list[Path]:
    return sorted(FOLDER.glob("[A-E][0-9][0-9].yaml"))


def words_of(sentence: str) -> list[str]:
    """SLP1 words without punctuation; a final M is the same as m."""
    return [re.sub("M$", "m", w) for w in re.sub(r"[^A-Za-z~_' ]", " ", sentence).split()]


def same(answer: str, typed: str) -> bool:
    """Is `typed` this answer? Words may stand in any order within a sentence; words tied with _ stay together."""
    rest = words_of(typed)
    for sentence in filter(str.strip, answer.split(".")):
        size = len(words_of(sentence.replace("_", " ")))
        if not _any_order(sentence.split(), rest[:size]):
            return False
        rest = rest[size:]
    return not rest


def _any_order(units: list[str], typed: list[str]) -> bool:
    if len(units) > 7:                            # too many orders to try: accept ours only
        return words_of(" ".join(units).replace("_", " ")) == typed
    return any(words_of(" ".join(order).replace("_", " ")) == typed for order in permutations(units))

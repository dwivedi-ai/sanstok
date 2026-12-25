"""The words the drills are made of, read from material.yaml."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from .. import library
from . import words
from .loading import syllabus

ANIMATE = frozenset("person divine animal bird fierce".split())


@dataclass(frozen=True)
class Noun:
    id: str
    hindi: tuple[str, str, str, str]               # one, one before को, many, many before को
    hindi_feminine: bool
    english: tuple[str, str]                       # one, many; the second is empty for what is not counted
    groups: frozenset[str]

    @property
    def counted(self) -> bool:
        return bool(self.english[1])

    def number(self, wish: int) -> int:
        """Parents and uncounted things stay in the singular."""
        return wish if self.counted and "parent" not in self.groups else 1

    @property
    def animate(self) -> bool:
        return bool(self.groups & ANIMATE)

    @property
    def genders(self) -> tuple[str, ...]:
        e = words.entry(self.id)
        return tuple(e.nominal.genders) if e and e.nominal else ()


@dataclass(frozen=True)
class Place:
    """A complement a verb calls for."""
    role: str
    cases: tuple[int, ...]                         # the case meant, then the others the rules allow as well
    groups: frozenset[str]
    after: str                                     # Hindi word behind it
    before: str                                    # English word before it


@dataclass(frozen=True)
class Verb:
    key: str
    id: str
    hindi: str
    past: tuple[str, ...]                          # four Hindi past forms, or none when regular
    ne: bool
    english: tuple[str, str, str]
    subjects: frozenset[str]
    places: tuple[Place, ...]
    many: bool = False
    liked: bool = False
    wish: bool = True
    only: str = ""


@dataclass(frozen=True)
class Adjective:
    id: str
    hindi: tuple[str, str, str]                    # one m, many m, f
    english: str
    suits: frozenset[str]

    def goes_with(self, noun: Noun) -> bool:
        without = {x for s in self.suits if "-" in s for x in s.split("-")[1:]}
        names = {s.split("-")[0] for s in self.suits}
        return noun.id not in without and (noun.id in names or bool(noun.groups & names))


@dataclass(frozen=True)
class Material:
    nouns: dict[str, Noun]
    verbs: dict[str, Verb]
    adjectives: dict[str, Adjective]
    numerals: dict[str, tuple[str, str]]


@lru_cache(maxsize=1)
def material() -> Material:
    raw = yaml.safe_load(Path(__file__).with_name("material.yaml").read_text(encoding="utf-8"))
    return Material(
        {k: _noun(k, v) for k, v in raw["nouns"].items()},
        {k: _verb(k, v) for k, v in raw["verbs"].items()},
        {k: _adjective(k, v) for k, v in raw["adjectives"].items()},
        {k: tuple(p.strip() for p in v.split("|")) for k, v in raw["numerals"].items()},
    )


@lru_cache(maxsize=1)
def levels() -> dict[str, int]:
    """1 to 5: the stage of the course in which a word is taught."""
    return {w: "ABCDE".index(lesson[0]) + 1 for lesson, plan in reversed(syllabus().items()) for w in plan["words"]}


def _noun(key: str, line: str) -> Noun:
    hindi, gender, english, groups = (p.strip() for p in line.split("|"))
    one, _, many = (p.strip() for p in english.partition(","))
    given = hindi.split()
    return Noun(key, tuple(given) if len(given) == 4 else _hindi_forms(hindi, gender == "f"), gender == "f", (one, many), frozenset(groups.split()))


def _hindi_forms(one: str, feminine: bool) -> tuple[str, str, str, str]:
    """The regular pattern of Hindi nouns: लड़का, लड़की, माला, किताब, घर."""
    if feminine:
        if one.endswith("ी"):
            return one, one, one[:-1] + "ियाँ", one[:-1] + "ियों"
        if one.endswith("ा"):
            return one, one, one + "एँ", one + "ओं"
        return one, one, one + "ें", one + "ों"
    if one.endswith("ा"):
        return one, one[:-1] + "े", one[:-1] + "े", one[:-1] + "ों"
    if one.endswith("ी"):
        return one, one, one, one[:-1] + "ियों"
    return one, one, one, one + "ों"


def _verb(key: str, raw: dict) -> Verb:
    entry_id = raw.get("verb", key)
    past = tuple(p.replace("_", " ") for p in raw.get("perf", "").split())
    english = tuple(p.replace("_", " ") for p in raw["en"].split())
    places = tuple(_place(entry_id, line) for line in raw.get("with", []))
    return Verb(key, entry_id, raw["hi"], past, raw.get("ne", False), english, frozenset(raw["subject"].split()), places,
                raw.get("many", False), raw.get("liked", False), raw.get("wish", True), raw.get("only", ""))


def _place(entry_id: str, line: str) -> Place:
    what, *around = (p.strip() for p in line.split("|"))
    role, case, *groups = what.split()
    after, before = around if around else ("", "")
    return Place(role, _cases(entry_id, role, int(case)), frozenset(groups), after, before)


def _cases(entry_id: str, role: str, meant: int) -> tuple[int, ...]:
    """The case meant and every other that a rule gives for the same participant. A case the rule ties to a condition
    of its own (svap + 2 "for a whole stretch of time") is left out: the sentence does not meet it."""
    frames = [f for f in library.frames(entry_id) if f.role == role and f.status == "rule" and f.voice in (None, "active")]
    together = [c for f in frames if meant in f.cases or f.note is None for c in f.cases]
    return tuple(dict.fromkeys([meant, *(together if any(meant in f.cases for f in frames) else [])]))


def _adjective(key: str, line: str) -> Adjective:
    hindi, english, suits = (p.strip() for p in line.split("|"))
    return Adjective(key, tuple(hindi.split()), english, frozenset(suits.split()))

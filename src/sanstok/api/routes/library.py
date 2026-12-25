"""The library: rules, passages, idioms, maxims, sayings, patterns, and the cards for revising a piece."""

from __future__ import annotations

from typing import Annotated

from fastapi import Query

from ...contracts import Bi, Model, PieceKind, RuleCard, Sa
from ...library import FalseFriend
from ...library.texts import EditingStep, Fault, Figure, Idiom, Maxim, Passage, Pattern, Saying
from ..errors import not_found
from ..parts import language, part
from . import router

api = router("library")
library, text = part("library"), part("text")

Q = Annotated[str | None, Query(max_length=200, description="Sanskrit in Devanagari or Latin letters, Hindi or English")]
Tag = Annotated[str | None, Query(max_length=60)]
Level = Annotated[int | None, Query(ge=1, le=5)]


class PassageCard(Model):
    """A passage in a list."""
    id: str
    level: int
    kind: str
    title: Bi
    author: Bi
    work: Bi
    start: Sa
    words: int
    tags: list[str]
    composed: bool


class Tagged(Model):
    id: str
    title: Bi


@api.get("/library/rules")
@language("library")
def list_rules(level: Level = None) -> list[RuleCard]:
    """Grammar in short cards: plain words, right examples, wrong ones. With `level`, what a learner of that level newly needs."""
    return library.rules(level)


@api.get("/library/rules/{rule_id}")
@language("library")
def get_rule(rule_id: str) -> RuleCard:
    """The card behind a `RuleRef`, by sutra number or name. A small sutra may be explained on the card of its neighbour, so the
    `id` of the answer can differ."""
    found = library.rule(rule_id)
    if found is None:
        raise not_found("rule", "इस नियम का कार्ड अभी नहीं है।", "There is no card for this rule yet.")
    return found


@api.get("/library/passages")
@language("library")
def list_passages(tag: Tag = None, level: Level = None) -> list[PassageCard]:
    """Passages to read and imitate, the easiest first."""
    return [PassageCard(id=p.id, level=p.level, kind=p.kind, title=p.title, author=p.author, work=p.work, start=_start(p.text), words=len(p.words),
                        tags=p.tags, composed=p.composed) for p in library.passages(tag=tag, level=level)]


def _start(whole: Sa) -> Sa:
    return Sa(**{name: value.strip().split("\n")[0][:80] for name, value in whole.model_dump().items()})


@api.get("/library/passages/{passage_id}")
@language("library")
def get_passage(passage_id: str) -> Passage:
    """Text, every word explained, translation, what makes it work, one exercise. To open a word's panel, give its `lemma` to /words/by-lemma."""
    found = library.passage(passage_id)
    if found is None:
        raise not_found("passage", "यह पाठ नहीं मिला।", "This passage was not found.")
    return found


@api.get("/library/idioms")
@language("library")
def list_idioms(q: Q = None, tag: Tag = None) -> list[Idiom]:
    """Set phrases and how to use them."""
    return library.idioms(q, tag)


@api.get("/library/maxims")
@language("library")
def list_maxims(q: Q = None, tag: Tag = None) -> list[Maxim]:
    """Nyayas: a picture that settles a point."""
    return library.maxims(q, tag)


@api.get("/library/sayings")
@language("library")
def list_sayings(q: Q = None, tag: Tag = None, misquoted: bool | None = None) -> list[Saying]:
    """Lines worth quoting. Those that are often misquoted carry a `correction`; `misquoted=true` gives only them, `false` only the others."""
    return [s for s in library.sayings(q, tag) if misquoted is None or (s.correction is not None) == misquoted]


@api.get("/library/patterns")
@language("library")
def list_patterns(level: Level = None) -> list[Pattern]:
    """Sentence frames of great writers, to fill with one's own content."""
    return library.patterns(level)


@api.get("/library/figures")
@language("library")
def list_figures() -> list[Figure]:
    """The eight figures of speech to learn first."""
    return library.figures()


@api.get("/library/faults")
@language("library")
def list_faults() -> list[Fault]:
    """The ten faults that do most damage, as questions to ask of one's own sentences."""
    return library.faults()


@api.get("/library/checklist")
@language("library")
def revising_steps(kind: PieceKind | None = None) -> list[EditingStep]:
    """The steps for revising a finished piece, for every kind or for one."""
    return library.checklist(kind)


@api.get("/library/tags")
@language("library")
def list_tags() -> list[Tagged]:
    """Every tag of the library with its name."""
    return [Tagged(id=key, title=title) for key, title in library.tags().items()]


@api.get("/library/false-friends")
@language("library")
def list_false_friends(word: Q = None) -> list[FalseFriend]:
    """Words that mean something else in Hindi: all of them, or those for one word."""
    return library.false_friends(text.to_slp1(word) if word else None)

"""The dictionary: one search box, word pages, and browsing by level, topic and commonness."""

from __future__ import annotations

from typing import Annotated

from fastapi import Query

from ...contracts import Entry, Lang, SearchResult
from ..describing import brief
from ..parts import language, part
from ..shapes import Browsed, EntryId, Topic
from ..wording import topic
from . import router
from .words import entry_of

api = router("dictionary")
dictionary = part("dictionary")
FARTHEST = 2_000                                   # how far browsing goes: the commonest words of a level or topic


@api.get("/dictionary/search")
@language("dictionary")
def search_dictionary(q: Annotated[str, Query(max_length=200)], lang: Lang | None = None,
                      limit: Annotated[int, Query(ge=1, le=50)] = 20) -> SearchResult:
    """Sanskrit in any script and any form, Hindi or English, the commonest first. `lang` keeps to meanings in that language.
    When a changed form was typed, the hit says `matched: "form"` and `form` holds it. `read_as` tells how Latin letters were understood."""
    if not q.strip():
        return SearchResult(query=q, read_as=[], hits=[])
    return dictionary.search(q, lang, limit)


@api.get("/dictionary/browse")
@language("dictionary")
def browse_dictionary(level: Annotated[int | None, Query(ge=1, le=5)] = None, topic: Annotated[str | None, Query(max_length=60)] = None,
                      offset: Annotated[int, Query(ge=0, lt=FARTHEST)] = 0, limit: Annotated[int, Query(ge=1, le=100)] = 50) -> Browsed:
    """The commonest words first, of one learner level, one topic, or both."""
    until = min(offset + limit, FARTHEST)
    found = dictionary.common(level, until + 1, topic=topic)
    return Browsed(words=[brief(e) for e in found[offset:until]], more=len(found) > until)


@api.get("/dictionary/topics")
@language("dictionary")
def list_topics() -> list[Topic]:
    """Topics to browse by, the largest first."""
    return [Topic(id=name, title=topic(name), words=count) for name, count in dictionary.topics().items()]


@api.get("/dictionary/{entry_id}")
@language("dictionary")
def get_entry(entry_id: EntryId) -> Entry:
    """The page of one word: meanings, warning for Hindi speakers, cases, examples, similar and related words."""
    return entry_of(entry_id)

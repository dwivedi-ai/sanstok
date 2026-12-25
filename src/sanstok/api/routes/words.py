"""The word panel: one click on a word, and everything it can become."""

from __future__ import annotations

from typing import Annotated

from fastapi import Query
from pydantic import Field

from ...contracts import Bi, Derivation, Entry, Family, Frame, Table, Voice, sa
from ..describing import Briefs, brief, clicked, form_in_words, hindi_missing
from ..errors import invalid, not_found
from ..learner import cards, learner
from ..parts import language, part
from ..shapes import CorpusLine, DescribeRequest, EntryId, ExplainRequest, WordBrief, WordByWord, WordPanel
from ..wording import kind_of
from . import router

api = router("words")
dictionary, forms, corpus, library, learn, reader, text = map(part, ("dictionary", "forms", "corpus", "library", "learn", "reader", "text"))

Upto8, Upto3 = Annotated[int, Field(ge=1, le=8)], Annotated[int, Field(ge=1, le=3)]     # Case; Number and Person: a query holds text, not the numbers of a Literal
BEGINNER = 3                                       # the buttons up to this level come first; the rest under "more"


def entry_of(entry_id: str) -> Entry:
    found = dictionary.get(entry_id)
    if found is None:
        raise not_found("word", "यह शब्द शब्दकोश में नहीं है।", "This word is not in the dictionary.")
    return found


@api.get("/words")
@language("dictionary")
def list_words(id: Annotated[list[EntryId], Query(max_length=100)]) -> list[WordBrief]:
    """Words in one line each, for links such as `synonyms`, `related` and `parts`. Ids that are not found are left out."""
    return Briefs().all(id)


@api.get("/words/find")
@language("reader")
def find_word(q: Annotated[str, Query(min_length=1, max_length=300)]) -> WordByWord:
    """A click on any Sanskrit word on the screen, in any script: what it is, which word it comes from. Joined words come apart."""
    return clicked(reader.read(q))


@api.get("/words/by-lemma")
@language("dictionary")
def find_lemma(q: Annotated[str, Query(min_length=1, max_length=200)]) -> list[WordBrief]:
    """The dictionary words with this basic form, as `lemma` in the word list of a passage. Give `slp1` or Devanagari."""
    slp1 = text.to_slp1(q, None if any(ord(c) > 127 for c in q) else "slp1")
    return [brief(e) for e in dictionary.by_lemma(slp1)]


@api.post("/words/describe")
@language("library")
def describe_forms(asked: DescribeRequest) -> list[Bi]:
    """Features in words, in the same order: "मध्यम पुरुष, एकवचन" / "you, singular"."""
    return [form_in_words(f) for f in asked.features]


@api.get("/words/{entry_id}")
@language("dictionary", "forms")
def open_word(entry_id: EntryId) -> WordPanel:
    """All the word panel shows at first: the entry, its kind, and the buttons a beginner needs. Tables are fetched one by one."""
    entry = entry_of(entry_id)
    family = forms.family(entry, upto=BEGINNER, tables=False)
    more = entry.verb is not None or len(forms.family(entry, upto=5, tables=False).transformations) > len(family.transformations)
    return WordPanel(entry=entry, kind=kind_of(entry), hindi_missing=hindi_missing(entry), family=family, more=more,
                     in_practice=f"word:{entry.id}" in cards())


@api.get("/words/{entry_id}/family")
@language("dictionary", "forms")
def word_family(entry_id: EntryId, upto: Annotated[int, Query(ge=1, le=5)] = BEGINNER, tables: bool = False) -> Family:
    """Everything the word can become, up to a learner level; `upto=5` is all of it ("more"). With `tables` a verb can take
    800 KB, so better fetch the one table a button names."""
    return forms.family(entry_of(entry_id), upto=upto, tables=tables)


@api.get("/words/{entry_id}/tables/{table_id}")
@language("dictionary", "forms")
def word_table(entry_id: EntryId, table_id: str, case: Annotated[list[Upto8] | None, Query()] = None,
               number: Annotated[list[Upto3] | None, Query()] = None, person: Annotated[list[Upto3] | None, Query()] = None) -> Table:
    """The table that a button names in `table`. `case`, `number` and `person` keep only a part of it, as the `only` of a lesson step asks."""
    found = forms.table(entry_of(entry_id), table_id)
    if found is None:
        raise not_found("table", "इस शब्द की ऐसी कोई तालिका नहीं है।", "This word has no such table.")
    return _only(found, {"case": case, "number": number, "person": person})


def _only(table: Table, wanted: dict[str, list[int] | None]) -> Table:
    wanted = {k: v for k, v in wanted.items() if v}
    if not wanted:
        return table
    fits = [[all(getattr(c.features, k) in v for k, v in wanted.items()) for c in row] for row in table.cells]
    rows = [i for i, row in enumerate(fits) if any(row)]
    columns = [j for j in range(len(table.columns)) if any(row[j] for row in fits)]
    if not rows:
        raise invalid("table.nothing_left", "इस तालिका में ऐसा कोई खाना नहीं है।", "This table has no such box.", ["case", "number", "person"])
    return table.model_copy(update={"rows": [table.rows[i] for i in rows], "columns": [table.columns[j] for j in columns],
                                    "cells": [[table.cells[i][j] for j in columns] for i in rows]})


@api.post("/words/{entry_id}/explain")
@language("dictionary", "forms")
def explain_form(entry_id: EntryId, asked: ExplainRequest) -> Derivation:
    """How a form was made: building blocks, one simple sentence, then the steps. Send the `features` of the clicked form,
    and its `text.slp1` when the box holds several forms."""
    entry = entry_of(entry_id)
    try:
        return forms.explain(entry, asked.features, asked.text)
    except ValueError:
        raise not_found("form", "इस शब्द का ऐसा रूप नहीं बनता।", "This word has no such form.") from None


@api.get("/words/{entry_id}/frames")
@language("dictionary", "library")
def word_frames(entry_id: EntryId, voice: Voice | None = None) -> list[Frame]:
    """Who and what a verb calls for, as questions, and the case for each. For "Build a sentence"."""
    found = library.frames(entry_of(entry_id).id)
    return [f for f in found if voice is None or f.voice in (None, voice)]


@api.get("/words/{entry_id}/examples")
@language("dictionary", "corpus")
def word_examples(entry_id: EntryId, limit: Annotated[int, Query(ge=1, le=20)] = 3) -> list[CorpusLine]:
    """Lines from old texts in which the word occurs. They have no translation."""
    entry = entry_of(entry_id)
    if entry.verb is not None:
        ids = [w.id for w in corpus.verb_lemmas(entry.verb)]
        found = corpus.examples(entry.lemma.slp1, limit=limit, ids=ids) if ids else []
    else:
        found = corpus.examples(entry.lemma.slp1, limit=limit, pos=entry.pos)
    return [CorpusLine(text=sa(x.text), hits=[(w.start, w.end) for i in x.hits if (w := x.words[i]).start is not None and w.end is not None],
                       work=x.work.title, author=x.work.author, location=x.location, prose=x.register == "prose", source=x.source.id)
            for x in found]


@api.put("/words/{entry_id}/practice")
@language("dictionary", "learn")
def save_word(entry_id: EntryId) -> WordBrief:
    """Save to practise: the word comes back among the cards from tomorrow on."""
    entry = entry_of(entry_id)
    with learner:
        learn.save_word(entry.id)
    return brief(entry)


@api.delete("/words/{entry_id}/practice")
@language("dictionary", "learn")
def drop_word(entry_id: EntryId) -> WordBrief:
    """Stop asking for this word."""
    entry = entry_of(entry_id)
    with learner:
        learn.save_word(entry.id, drop=True)
    return brief(entry)

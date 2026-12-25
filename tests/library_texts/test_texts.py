"""The files of content/library keep their promises, and the functions find things in them."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any, Iterator

import pytest
import yaml
from pydantic import BaseModel

from sanstok.contracts import Bi, Example, Sa, Source
from sanstok.library import texts
from sanstok.paths import content_dir

PUNCTUATION = {"।", "॥", "…"}
EVERYTHING = {
    "idiom": texts.idioms(), "maxim": texts.maxims(), "saying": texts.sayings(), "passage": texts.passages(),
    "pattern": texts.patterns(), "fault": texts.faults(), "figure": texts.figures(),
    "step": list(texts._items(texts.EditingStep, "checklist.yaml")),
}
ITEMS = [pytest.param(item, id=f"{kind}:{item.id}") for kind, items in EVERYTHING.items() for item in items]
PASSAGES = [pytest.param(p, id=p.id) for p in texts.passages()]


def inside(value: Any, wanted: type) -> Iterator[Any]:
    """Every object of this type anywhere in a model."""
    if isinstance(value, wanted):
        yield value
    if isinstance(value, BaseModel):
        for name in type(value).model_fields:
            yield from inside(getattr(value, name), wanted)
    elif isinstance(value, list):
        for part in value:
            yield from inside(part, wanted)


def test_counts():
    assert len(texts.idioms()) == 82
    assert len(texts.maxims()) == 60
    assert len([s for s in texts.sayings() if not s.correction]) == 70
    assert len(texts.sayings(tag="misquoted")) >= 20
    assert len(texts.faults()) == 10
    assert len(texts.figures()) == 8
    kinds = Counter(p.kind for p in texts.passages())
    assert kinds["reader"] >= 30 and kinds["model"] >= 20
    assert {p.level for p in texts.passages()} == {1, 2, 3, 4, 5}


@pytest.mark.parametrize("kind", EVERYTHING)
def test_ids_are_unique(kind):
    ids = [item.id for item in EVERYTHING[kind]]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", id) for id in ids)


@pytest.mark.parametrize("item", ITEMS)
def test_both_languages_are_filled(item):
    for text in inside(item, Bi):
        assert text.hi.strip() and text.en.strip(), text
        assert re.search("[\u0900-\u097f]", text.hi) or not re.search("[a-zA-Z]{12,}", text.hi), text
        assert text.hi == text.hi.strip() and text.en == text.en.strip()
        if text.hi != "sanstok":
            assert re.search("[\u0900-\u097f]", text.hi), text


@pytest.mark.parametrize("item", ITEMS)
def test_sanskrit_is_clean(item):
    for text in inside(item, Sa):
        assert text.deva.strip() == text.deva and text.deva
        assert not re.search("[a-zA-Z]", text.deva), text.deva
        assert not re.search("[\u0900-\u097f]", text.iast), text.iast


SOURCES = {id for path in (content_dir() / "sources").glob("*.yaml") for id in yaml.safe_load(path.read_text("utf-8"))}
OWN_SOURCES = yaml.safe_load((content_dir() / "sources" / "library_texts.yaml").read_text("utf-8"))


@pytest.mark.parametrize("item", ITEMS)
def test_sources_are_defined(item):
    for source in inside(item, Source):
        assert source.id in OWN_SOURCES, source.id
    for example in inside(item, Example):
        assert example.composed != (example.source is not None), example.text.iast


@pytest.mark.parametrize("item", ITEMS)
def test_checked_means_a_link(item):
    if getattr(item, "check", None) != "checked":
        return
    found = [s for s in inside(item, Source)]
    assert found, "checked, but no source"
    assert all(s.url.startswith("https://") and s.where for s in found)
    assert "gretil" not in str(found) and "sanskritdocuments" not in str(found)


def test_no_unused_source():
    used = {s.id for items in EVERYTHING.values() for item in items for s in inside(item, Source)}
    assert used == set(OWN_SOURCES)
    assert all(set(entry) == {"label", "url", "licence"} for entry in OWN_SOURCES.values())


def test_tags_are_named():
    used = {tag for items in EVERYTHING.values() for item in items for tag in getattr(item, "tags", [])}
    assert used == set(texts.tags())


@pytest.mark.parametrize("p", PASSAGES)
def test_every_word_is_glossed(p):
    written = [chunk for chunk in p.text.deva.split() if chunk not in PUNCTUATION]
    glossed: list[str] = []
    for word in p.words:                             # words that share a chunk follow each other
        if not glossed or glossed[-1] != word.at or len(glossed) < len(written) and _new_chunk(glossed, written, word.at):
            glossed.append(word.at)
    assert glossed == written


def _new_chunk(glossed: list[str], written: list[str], at: str) -> bool:
    """The same chunk written twice in a row (द द द) counts each time."""
    return written[len(glossed)] == at


@pytest.mark.parametrize("p", PASSAGES)
def test_passage_is_whole(p):
    assert p.works and p.tags
    assert p.composed == (p.source is None)
    assert p.composed or p.location
    for word in p.words:
        f = word.features
        assert f.pos == "ind" or f.lakara or f.krt in {"tva", "ya_absolutive", "tum"} or (f.case and f.number), word.word.iast
        assert not (f.lakara and f.case)


def test_patterns_point_to_real_passages():
    for pattern in texts.patterns():
        assert not pattern.passage or texts.passage(pattern.passage), pattern.id


def test_checklist_follows_the_kind():
    general = [s.id for s in texts.checklist()]
    verse = [s.id for s in texts.checklist("verse")]
    assert set(general) < set(verse)
    assert [s.order for s in texts.checklist("verse")] == sorted(s.order for s in texts.checklist("verse"))


@pytest.mark.parametrize("query", ["धैर्य", "dhairya", "धीरज", "courage"])
def test_search_in_any_language(query):
    assert texts.idioms(query)


def test_search_forgives_spelling_and_script():
    assert texts.maxims("andha") and texts.maxims("अंध")
    assert "udyamena-hi" not in {i.id for i in texts.idioms("zzzz")}
    assert texts.sayings("vasudhaiva kutumbakam")[0].correction


def test_filters():
    assert all(p.level == 1 for p in texts.passages(level=1))
    assert all("grief" in p.tags for p in texts.passages(tag="grief"))
    assert all(p.level == 2 for p in texts.patterns(level=2))
    assert texts.passages()[0].level == 1
    assert texts.passage("no-such-passage") is None


def test_form_codes():
    f = texts.parse_form("v.lat.3.1.pass.caus")
    assert (f.lakara, f.person, f.number, f.voice, f.derived) == ("lat", 3, 1, "passive", "causative")
    f = texts.parse_form("v.ta.m.1.1")
    assert (f.krt, f.gender, f.case, f.number) == ("ta", "m", 1, 1)
    assert texts.parse_form("pron.-.6.1").gender is None
    assert texts.describe_form(texts.parse_form("ind")).en == "never changes"


def test_every_form_has_a_name():
    """Each kind of form in the contract can be said in words, the nouns made from verbs included."""
    from typing import get_args

    from sanstok.contracts import Features, Krt
    for krt in get_args(Krt):
        said = texts.describe_form(Features(pos="n", krt=krt))
        assert said.hi and said.en and said.en != "never changes", krt

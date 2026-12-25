from __future__ import annotations

import re
from typing import get_args

import pytest
import yaml
from pydantic import BaseModel

from sanstok import paths
from sanstok import writing as w
from sanstok.contracts import Bi, PieceKind, Source

KINDS = [k for k in get_args(PieceKind) if k != "sample"]
SOURCES = yaml.safe_load((paths.content_dir() / "sources" / "writing.yaml").read_text(encoding="utf-8"))


def _inside(model, kind):
    if isinstance(model, kind):
        yield model
    elif isinstance(model, list):
        for item in model:
            yield from _inside(item, kind)
    elif isinstance(model, BaseModel):
        for name in type(model).model_fields:
            yield from _inside(getattr(model, name), kind)


def test_there_is_one_for_every_kind():
    assert {t.kind for t in w.templates()} == set(KINDS)
    assert w.template("sample") is None


@pytest.mark.parametrize("kind", KINDS)
def test_both_languages_and_known_sources(kind):
    template = w.template(kind)
    for text in _inside(template, Bi):
        assert re.search("[\u0900-\u097f]", text.hi) and text.en.strip()
        assert not re.search("[A-Za-z]", text.hi)
        assert len(text.en) > 1 and not text.en.startswith(" ")
    assert all(source.id in SOURCES for source in _inside(template, Source))
    parts = [part.id for part in template.parts]
    assert len(parts) == len(set(parts)) >= 4 and all(part.questions for part in template.parts)
    assert {formula.part for formula in template.formulas} <= set(parts)


@pytest.mark.parametrize("kind", KINDS)
def test_sanskrit_lines_are_sourced_and_convert_cleanly(kind):
    for formula in w.template(kind).formulas:
        assert formula.source.id in SOURCES
        assert formula.text.deva and re.fullmatch(r"[\x20-\x7e]+", formula.text.slp1)
        assert not re.search("[\u0900-\u097f]", formula.text.iast)


def test_sources_are_complete():
    for source in SOURCES.values():
        assert source.keys() == {"label", "url", "licence"} and source["url"].startswith("https://")


def test_licences_are_offered_but_never_chosen():
    found = w.licences()
    assert {"CC BY 4.0", "CC BY-SA 4.0", "CC0 1.0"} <= {x.id for x in found if x.good_for_lasting}
    assert w.create("essay", "x").licence == ""

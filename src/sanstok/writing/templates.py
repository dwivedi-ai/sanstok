"""Guides for each kind of writing: what each part is for, and questions that help fill it."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from .. import paths
from ..contracts import Bi, Model, PieceKind, Sa, Source


class TemplatePart(Model):
    id: str
    name: str = ""                                 # the traditional Sanskrit name, where a source gives one
    title: Bi
    what: Bi
    questions: list[Bi]
    optional: bool = False


class Formula(Model):
    """A set phrase or model line. Always from a source, never composed for sanstok."""
    part: str                                      # id of the part it belongs to
    text: Sa
    meaning: Bi
    note: Bi | None = None
    source: Source


class Template(Model):
    kind: PieceKind
    title: Bi
    what: Bi                                       # what this form is good for
    parts: list[TemplatePart]
    tips: list[Bi]
    formulas: list[Formula] = []
    sources: list[Source]


class Licence(Model):
    """A licence the writer may choose. The program never chooses one."""
    id: str                                        # what goes into Piece.licence
    name: Bi
    allows: Bi
    url: str
    good_for_lasting: bool


def _folder() -> Path:
    return paths.content_dir() / "templates"


def _load(name: str) -> Any:
    return yaml.safe_load((_folder() / f"{name}.yaml").read_text(encoding="utf-8"))


def _formula(data: dict[str, Any]) -> dict[str, Any]:
    from ..text import iast, to_slp1

    slp1 = to_slp1(data["text"], "devanagari")
    return data | {"text": Sa(slp1=slp1, deva=data["text"], iast=iast(slp1))}


@lru_cache
def template(kind: PieceKind) -> Template | None:
    """The guide for one kind of piece. A timed sample has none: it is written alone."""
    if not (_folder() / f"{kind}.yaml").is_file():
        return None
    data = _load(kind)
    return Template(kind=kind, **data | {"formulas": [_formula(f) for f in data.get("formulas", [])]})


def templates() -> list[Template]:
    """All guides, the easiest form first."""
    order: list[PieceKind] = ["journal", "letter", "memoir", "story", "essay", "speech", "teaching", "verse"]
    return [found for kind in order if (found := template(kind))]


@lru_cache
def licences() -> list[Licence]:
    return [Licence(**entry) for entry in _load("licences")]

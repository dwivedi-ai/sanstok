"""Abusive words, and pieces of a meaning that are plainly wrong: taken out of the sources before anybody reads them (left_out.tsv).
A sense without Hindi is better than one that a learner would be ashamed to repeat."""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from collections.abc import Iterable
from functools import cache
from importlib.resources import files


@cache
def _table() -> dict[tuple[str, str], set[str]]:
    out: dict[tuple[str, str], set[str]] = defaultdict(set)
    for line in files(__package__).joinpath("left_out.tsv").read_text(encoding="utf-8").splitlines():
        if line and line[0] != "#":
            where, row, piece, _ = unicodedata.normalize("NFC", line).split("\t")     # ड़ has two spellings
            out[where, row].add(piece)
    return dict(out)


def abusive(text: str, language: str) -> bool:
    return not _table()[language, "*"].isdisjoint(re.split(r"[\s,;:/()“”-]+", unicodedata.normalize("NFC", text).lower()))


def right(pieces: Iterable[str], where: str, row: str) -> list[str]:
    """Without the pieces that do not translate the word."""
    wrong = _table().get((where, row), ())
    return [p for p in pieces if unicodedata.normalize("NFC", p) not in wrong]


def hindi(pieces: Iterable[str], where: str, row: str) -> list[str]:
    """The Hindi of a source, as far as it may be shown."""
    return [p for p in right(pieces, where, row) if not abusive(p, "hi")]

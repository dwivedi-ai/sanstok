"""Second opinion: the 9,007 tables of ashtadhyayi.com. Skipped when the download is absent.

Fails when a table that used to agree no longer does. Agreement means: every form the site prints is
among ours. Forms that only we give are not checked here."""

from __future__ import annotations

from pathlib import Path

import pytest

import shabda_tables

pytestmark = pytest.mark.skipif(not shabda_tables.FILE.exists(), reason="data/sources/ashtadhyayi-shabda is not downloaded")


def reviewed() -> dict[tuple[str, str], int]:
    """(stem, gender) -> the largest number of boxes known to differ."""
    lines = Path(__file__).with_name("shabda_differences.tsv").read_text(encoding="utf-8").splitlines()
    out: dict[tuple[str, str], int] = {}
    for line in lines:
        if not line.startswith(("#", "stem\t")):
            stem, gender, boxes, _ = line.split("\t")
            out[stem, gender] = max(out.get((stem, gender), 0), int(boxes))
    return out


def test_no_new_differences():
    known = reviewed()
    tables = shabda_tables.tables()
    assert len(tables) == 9007
    differing = {(t.stem, t.gender): n for t in tables if (n := shabda_tables.best(t)) > known.get((t.stem, t.gender), 0)}
    assert not differing

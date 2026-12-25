"""The form of content/meanings/*.txt. Whether a meaning is right can only be judged by a reader; the page of Vaidya's
dictionary is compared with the digital text."""

from __future__ import annotations

import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import pytest
import yaml

from sanstok.paths import content_dir, data_dir

sys.path.append(str(Path(__file__).parents[1] / "glosses"))
from gloss_files import fold  # noqa: E402

FILES = sorted((content_dir() / "meanings").glob("*.txt"))
USAGE = {"classical", "vedic", "modern", "technical", "disputed"}
SOURCES = {"vaidya", "dcs", "wiktionary", "ashtadhyayi"}
_HI = re.compile(r"[\u0900-\u097F ,()/?!’“”\-–]+")
_EN = re.compile(r"[A-Za-zāīūṛṝḷṃḥṅñṭḍṇśṣĀĪŪṚṬḌṆŚṢÑéèö0-9 ,()/?!’'“”.\-–]+")
_VAIDYA = re.compile(r"<L>[\d.]+<pc>(\d+)-\d+<k1>([^<]*)")


def lines(path: Path) -> list[list[str]]:
    return [[p.strip() for p in line.split("|")] for line in path.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]


def _wrong(row: list[str]) -> list[str]:
    if not 5 <= len(row) <= 8:
        return [f"{len(row)} fields"]
    wid, hi, en, usage, source, where, note_hi, note_en = (row + [""] * 8)[:8]
    found = []
    if not re.fullmatch(r"[A-Za-z~'-]+\.(n|adj|ind|pron|num|name|v\d+)(\.\d+)?", wid):
        found.append("id")
    for name, text, allowed, longest in (("hi", hi, _HI, 70), ("en", en, _EN, 90)):
        if not text or not allowed.fullmatch(text):
            found.append(f"{name}: a sign that does not belong there, or empty")
        if len(text) > longest:
            found.append(f"{name}: too long for a gloss ({len(text)})")
        if text.count("(") != text.count(")") or re.search(r",\s*(,|$)|\s,", text):
            found.append(f"{name}: brackets or commas")
    if usage not in USAGE or source not in SOURCES:
        found.append("usage or source")
    if source == "vaidya" and not where.isdigit():
        found.append("page")
    if bool(note_hi) != bool(note_en) or re.search("[A-Za-z]", note_hi) or re.search("[\u0900-\u097F]", note_en):
        found.append("note")
    return found


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_every_line_is_well_formed(path):
    bad = {" | ".join(row)[:110]: w for row in lines(path) if (w := _wrong(row))}
    assert not bad, bad


def test_a_word_stands_in_one_place():
    here = Counter()
    for path in FILES:
        last = None
        for row in lines(path):
            here[row[0]] += row[0] != last                       # the lines of one word stand together
            last = row[0]
    assert not {w for w, n in here.items() if n > 1}
    glossed = {e["id"] for p in (content_dir() / "glosses").glob("*.yaml")
               for e in yaml.load(p.read_text(encoding="utf-8"), yaml.CSafeLoader)["entries"]}
    assert not glossed & here.keys()


def test_meanings_are_different():
    for path in FILES:
        seen = Counter((row[0], row[1]) for row in lines(path)) + Counter((row[0], row[2]) for row in lines(path))
        assert not {k for k, n in seen.items() if n > 1}
        most = Counter(row[0] for row in lines(path))
        assert not {w for w, n in most.items() if n > (4 if ".v" in w else 3)}


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_words_are_in_the_dictionary(path):
    if not (data_dir() / "dictionary.db").exists():
        pytest.skip("no dictionary")
    from sanstok import dictionary
    assert not [row[0] for row in lines(path) if dictionary.get(row[0]) is None]        # an old id opens its word too


@lru_cache(maxsize=1)
def _pages() -> dict[str, set[int]]:
    source = data_dir() / "sources/vaidya/lrv.txt"
    if not source.exists():
        pytest.skip("the text of the dictionary is not here")
    pages: dict[str, set[int]] = {}
    for page, word in _VAIDYA.findall(source.read_text(encoding="utf-8")):
        pages.setdefault(fold(word), set()).add(int(page))
    return pages


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_the_page_is_the_page(path):
    """The word begins on the page named, or on the one before it (a long article runs on)."""
    bad = {}
    for row in lines(path):
        if row[4] != "vaidya":
            continue
        word = re.sub(r"\.(v?\d+|n|adj|ind|pron|num|name)(\.\d+)?$", "", row[0]).split("-")[-1]
        pages = _pages().get(fold(word), set())
        if not any(int(row[5]) - p in (0, 1, 2) for p in pages):
            bad[row[0]] = (row[5], sorted(pages))
    assert not bad, bad

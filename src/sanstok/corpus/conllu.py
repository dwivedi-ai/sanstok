"""Reads the DCS chapters: lines of text, and in them runs of letters (chunks) with the words each run holds."""

from __future__ import annotations

import io
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from functools import lru_cache

from .source import chapters
from .translit import to_slp1

slp1 = lru_cache(maxsize=150_000)(to_slp1)       # for words; whole lines hardly ever repeat


@dataclass(slots=True)
class RawWord:
    printed: str                                  # DCS FORM: real print for a word that stands free, else = listed
    listed: str                                   # DCS Unsandhied
    lemma_id: int
    lemma: str
    upos: str
    tag: str                                      # DCS FEATS
    punct: str                                    # "", "comma" or "fullStop" after this word


@dataclass(slots=True)
class Chunk:
    printed: str
    words: list[RawWord]


@dataclass(slots=True)
class Line:
    dcs_id: int
    verse: int                                    # DCS sent_counter: a verse, or a paragraph of prose
    part: int                                     # DCS sent_subcounter: line inside it
    text: str
    chunks: list[Chunk] = field(default_factory=list)


@dataclass(slots=True)
class Chapter:
    id: int
    work: str
    name: str                                     # "Hitop, 1"
    lines: list[Line]


def read(archive: zipfile.ZipFile) -> Iterator[Chapter]:
    for name in chapters(archive):
        with archive.open(name) as raw:
            yield parse(io.TextIOWrapper(raw, encoding="utf-8"))


def parse(rows: Iterator[str]) -> Chapter:
    chapter = Chapter(0, "", "", [])
    line: Line | None = None
    run_end = 0
    for row in rows:
        row = row.rstrip("\n")
        if not row:
            continue
        if row[0] == "#":
            run_end = 0
            line = _comment(row, chapter, line)
            continue
        cells = row.split("\t")
        if "-" in cells[0]:
            run_end = int(cells[0].split("-")[1])
            line.chunks.append(Chunk(slp1(cells[1]), []))
            continue
        word = _word(cells)
        if int(cells[0]) <= run_end:
            line.chunks[-1].words.append(word)
        else:
            line.chunks.append(Chunk(word.printed, [word]))
    return chapter


def _comment(row: str, chapter: Chapter, line: Line | None) -> Line | None:
    key, _, value = row.lstrip("# ").partition(":" if row.startswith("##") else "=")
    key, value = key.strip(), value.strip()
    match key:
        case "text" if row.startswith("##"):
            chapter.work = value
        case "chapter":
            chapter.name = value
        case "chapter_id":
            chapter.id = int(value)
        case "text":
            line = Line(0, 0, 0, to_slp1(value))
            chapter.lines.append(line)
        case "sent_id":
            line.dcs_id = int(value)
        case "sent_counter" if value:
            line.verse = int(value)
        case "sent_subcounter" if value:
            line.part = int(value)
    return line


def _word(cells: list[str]) -> RawWord:
    misc = dict(kv.partition("=")[::2] for kv in cells[9].split("|"))
    return RawWord(
        printed=slp1(cells[1]), listed=slp1(misc["Unsandhied"]), lemma_id=int(misc["LemmaId"]), lemma=slp1(cells[2]),
        upos=cells[3], tag="" if cells[5] == "_" else cells[5], punct=misc.get("Punctuation", ""),
    )

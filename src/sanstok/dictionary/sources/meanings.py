"""Our own Hindi and English for common words that the sources know only in English: content/meanings/*.txt, a line for a meaning.

    id|hi|en|usage|source|where|note hi|note en

A line that cannot be used is reported with its place and the reason; it never stops the build.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from ...text import normalize
from ..records import RawSense

USAGE = {"classical", "vedic", "modern", "technical", "disputed"}
SOURCES = {"vaidya", "dcs", "wiktionary", "ashtadhyayi"}


@dataclass(slots=True)
class Line:
    file: str
    number: int
    id: str
    sense: RawSense | None                          # None when the line is not well formed
    why: str = ""

    def report(self, why: str = "") -> dict[str, str | int]:
        return {"file": self.file, "line": self.number, "id": self.id, "why": why or self.why}


def digest(folder: Path) -> str:
    """Tells whether the lines have changed since a build."""
    found = hashlib.sha256()
    for path in sorted(folder.glob("*.txt")):
        found.update(path.name.encode() + b"\n" + path.read_bytes())
    return found.hexdigest()


def lines(folder: Path) -> Iterator[Line]:
    for path in sorted(folder.glob("*.txt")):
        for number, text in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if text.strip() and not text.lstrip().startswith("#"):
                yield _line(path.name, number, [p.strip() for p in text.split("|")])


def _line(file: str, number: int, parts: list[str]) -> Line:
    wid = normalize(parts[0])
    if not 5 <= len(parts) <= 8:
        return Line(file, number, wid, None, f"{len(parts)} fields instead of 5 to 8")
    _, hi, en, usage, source, where, note_hi, note_en = (parts + [""] * 3)[:8]
    if not (wid and hi and en):
        return Line(file, number, wid, None, "id, Hindi or English is empty")
    if usage not in USAGE or source not in SOURCES:
        return Line(file, number, wid, None, f"unknown usage or source: {usage}, {source}")
    if source == "vaidya" and where.isdigit():
        where = f"p. {where}"
    note = {"hi": note_hi, "en": note_en} if note_hi and note_en else None
    return Line(file, number, wid, RawSense(en, hi, usage, where=where, src=source, hi_by="sanstok", note=note))

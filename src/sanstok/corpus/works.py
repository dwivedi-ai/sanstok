"""What each DCS text is: kind, author, period. DCS gives a time slot for each and verse or prose for the Vedic and
epic ones; the rest is in works.tsv, written by hand.

Period. The archive does not explain its time slots 1 to 5. Read off the texts in them they run: Vedic; epic, early
Buddhist and early shastra; Gupta age to about 900; about 900 to 1400; later. Five texts sit in a slot that is plainly
wrong or have none, and works.tsv overrides them.

Prose or verse is decided line by line, see metre.py. For Vedic texts, whose metres are freer, DCS's own label holds.
"""

from __future__ import annotations

import csv
import io
import zipfile
from dataclasses import dataclass
from importlib.resources import files
from typing import Literal
from xml.etree import ElementTree

from ..contracts import Bi

Period = Literal["vedic", "early", "classical", "medieval", "late"]
Genre = Literal[
    "veda", "epic", "story", "poetry", "purana", "law", "treatise", "philosophy", "buddhist", "commentary", "medicine",
    "alchemy", "lexicon", "tantra",
]
_SLOT: dict[str, Period] = {"1": "vedic", "2": "early", "3": "classical", "4": "medieval", "5": "late"}

PERIODS: dict[Period, Bi] = {
    "vedic": Bi(hi="वैदिक काल", en="Vedic"),
    "early": Bi(hi="महाकाव्य काल, लगभग 300 ई. तक", en="epic and early classical, to about 300 CE"),
    "classical": Bi(hi="शास्त्रीय काल, लगभग 300 से 900 ई.", en="classical, about 300 to 900 CE"),
    "medieval": Bi(hi="मध्यकाल, लगभग 900 से 1400 ई.", en="medieval, about 900 to 1400 CE"),
    "late": Bi(hi="उत्तर मध्यकाल, 1400 ई. के बाद", en="late, after about 1400 CE"),
}
_CLASSICAL_PERIODS = ("early", "classical", "medieval")
_CLASSICAL_GENRES = ("epic", "story", "poetry", "purana", "law", "treatise", "philosophy")


@dataclass(frozen=True, slots=True)
class WorkFacts:
    title: str                                    # as in DCS, IAST
    genre: Genre
    author: str                                   # IAST, "" when unknown, disputed or many
    tier: int                                     # 3 = best for a beginner's examples ... 0 = technical or Vedic
    period: Period

    @property
    def classical(self) -> bool:
        return self.genre in _CLASSICAL_GENRES and self.period in _CLASSICAL_PERIODS


def facts(archive: zipfile.ZipFile) -> dict[str, WorkFacts]:
    slots = {c.findtext("textName"): c.findtext("dcsTimeSlot") for c in _chapters(archive)}
    out = {}
    for row in _table():
        period = row["period"] or _SLOT.get(slots.get(row["title"], ""), "medieval")
        out[row["title"]] = WorkFacts(row["title"], row["genre"], row["author"], int(row["tier"]), period)
    return out


def vedic_registers(archive: zipfile.ZipFile) -> dict[int, bool]:
    """Chapter id to "is verse", where DCS says so."""
    return {
        int(c.findtext("chapterId")): c.findtext("details/register") == "metrical"
        for c in _chapters(archive) if c.findtext("details/register")
    }


def _chapters(archive: zipfile.ZipFile) -> list[ElementTree.Element]:
    with archive.open("lookup/chapter-info.xml") as stream:
        return ElementTree.parse(stream).getroot().findall("chapter")


def _table() -> list[dict[str, str]]:
    text = (files(__package__) / "works.tsv").read_text(encoding="utf-8")
    rows = "".join(line for line in io.StringIO(text) if not line.startswith("#"))
    return list(csv.DictReader(io.StringIO(rows), delimiter="\t"))

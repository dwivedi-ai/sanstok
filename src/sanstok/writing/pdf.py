"""The archival PDF (PDF/A-2a, also PDF/UA-1), made on this computer with Typst.

The rest of the program uses only `problem`, `make` and `copies_back`, so the maker can be replaced.
"""

from __future__ import annotations

import json
import re
import shutil
import tempfile
from importlib.util import find_spec
from pathlib import Path
from typing import Any

from ..contracts import Bi
from . import fonts
from .akshara import FAMILY, Aksharas, aksharas
from .document import Document, Section, day_of
from .errors import PdfUnavailable
from .files import TEMPORARY

STANDARDS = ["a-2a", "ua-1"]
_NEEDED = {"typst": "typst", "fontTools": "fonttools", "uharfbuzz": "uharfbuzz"}
_LINE = 25.5                                       # width of a text line in ems; see page.typ
_CAN_BE_TOO_LONG = 25                              # characters; shorter words always fit on a line
_STOP = re.compile(r"\S+ (?:[।॥]|\|\|?)(?: ?[०-९0-9]+ ?(?:॥|\|\|))?")    # a danda must not begin a line
_DEVANAGARI = re.compile("[\u0900-\u0963\u0971-\u097f\u200c\u200d]+")
_LATIN_SYLLABLE = re.compile(r"[^\W\daāiīuūṛṝḷḹeo]*[aāiīuūṛṝḷḹeo]+[ṃḥ]?|.")


def problem() -> Bi | None:
    """Why no PDF can be made here, or None."""
    missing = [package for module, package in _NEEDED.items() if find_spec(module) is None]
    if missing:
        names = " ".join(missing)
        return Bi(hi=f"PDF बनाने के लिए ज़रूरी भाग स्थापित नहीं हैं: {names}। यह चलाइए: uv add {names}",
                  en=f"The parts needed to make a PDF are not installed: {names}. Run: uv add {names}")
    return fonts.problem()


def make(document: Document, path: Path) -> list[str]:
    """Write the PDF. Returns the characters that no font could draw; the page shows their Unicode numbers."""
    trouble = problem()
    if trouble:
        raise PdfUnavailable(trouble)
    undrawn: set[str] = set()
    try:
        made = _typeset(document, undrawn, path.parent)
    except Exception:                              # its message could quote the text
        raise PdfUnavailable(Bi(hi="PDF नहीं बन सका। बाकी सभी फ़ाइलें ठीक हैं।",
                                en="The PDF could not be made. All the other files are fine.")) from None
    path.write_bytes(made)
    return sorted(undrawn)


def _typeset(document: Document, undrawn: set[str], beside: Path) -> bytes:
    import typst

    shaper = Aksharas(fonts.folder() / name for name in (fonts.MAIN, fonts.SPARE))
    data = _data(document, shaper, undrawn)
    with tempfile.TemporaryDirectory(prefix=TEMPORARY, dir=beside) as made_in:
        folder = Path(made_in)
        shaper.write_font("\n".join(_strings(data)), folder / "akshara.otf")
        for name in (fonts.MAIN, fonts.SPARE):
            shutil.copy(fonts.folder() / name, folder)
        shutil.copy(Path(__file__).with_name("page.typ"), folder)
        (folder / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return typst.compile(str(folder / "page.typ"), root=str(folder), font_paths=[str(folder)],
                             ignore_system_fonts=True, pdf_standards=STANDARDS)


def copies_back(path: Path, text: str) -> bool | None:
    """Copy the first words of the text out of the PDF and compare. None if that cannot be tried here."""
    wanted = "".join(_DEVANAGARI.findall(text)[:5])
    if not wanted or find_spec("pypdf") is None:
        return None
    from pypdf import PdfReader

    return any(wanted in "".join(_DEVANAGARI.findall(page.extract_text())) for page in PdfReader(path).pages[:10])


# ------------------------------------------------------------------ preparing the words

def _data(document: Document, shaper: Aksharas, undrawn: set[str]) -> dict[str, Any]:
    def clean(text: str) -> str:
        return _drawable(text, shaper, undrawn)

    def pair(bi: Bi) -> dict[str, str]:
        return {"hi": clean(bi.hi), "en": clean(bi.en)}

    def rows(facts: list[tuple[Bi, Bi]]) -> list[dict]:
        return [{"label": pair(label), "value": pair(value)} for label, value in facts]

    def section(s: Section) -> dict[str, Any]:
        lang, _, script = s.lang.partition("-")
        return {"heading": pair(s.heading), "lang": lang, "script": (script.lower() or "deva") if lang == "sa" else None,
                "note": pair(s.note) if s.note else None,
                "stanzas": [{"whole": sum(map(len, lines)) < 400 and len(lines) <= 6,
                             "lines": [_runs(clean(line), shaper) for line in lines]} for lines in _stanzas(s.body)],
                "glosses": [{"word": clean(g.word.deva), "latin": clean(g.word.iast), "meaning": pair(g.meaning)}
                            for g in s.glosses]}

    day = day_of(document.piece.updated)
    return {
        "fonts": [FAMILY, "Shobhika", "Tiro Devanagari Sanskrit"], "digits": list("०१२३४५६७८९"),
        "title": clean(document.title), "author": [document.piece.author] if document.piece.author else [],
        "date": [day.year, day.month, day.day], "date_line": document.date_line,
        "facts": rows(document.facts), "sections": [section(s) for s in document.sections],
        "closing_line": clean(document.closing_line), "closing": rows(document.closing),
        "left_out": [pair(b) for b in document.left_out]}


def _stanzas(body: str) -> list[list[str]]:
    """Groups of lines between empty lines."""
    groups: list[list[str]] = [[]]
    for line in body.splitlines():
        if line.strip():
            groups[-1].append(line)
        elif groups[-1]:
            groups.append([])
    return [group for group in groups if group]


def _runs(line: str, shaper: Aksharas) -> list[tuple[str, str]]:
    """Cut a line into ordinary text, parts that must stay on one line, and forced line ends."""
    runs: list[tuple[str, str]] = []
    at = 0
    for stop in _STOP.finditer(line):
        if _too_long(stop.group(), shaper):
            continue
        runs += _plain(line[at:stop.start()], shaper)
        runs.append(("keep", stop.group()))
        at = stop.end()
    runs += _plain(line[at:], shaper)
    return runs[1:] if runs and runs[0][0] == "break" else runs


def _plain(text: str, shaper: Aksharas) -> list[tuple[str, str]]:
    runs: list[tuple[str, str]] = []
    for part in re.split(r"(\S+)", text):
        if _too_long(part, shaper):
            runs += [("break", ""), *_divided(part, shaper)]
        elif runs and runs[-1][0] == "text":
            runs[-1] = ("text", runs[-1][1] + part)
        elif part:
            runs.append(("text", part))
    return runs


def _too_long(word: str, shaper: Aksharas) -> bool:
    return len(word) > _CAN_BE_TOO_LONG and shaper.width(word) > _LINE


def _divided(word: str, shaper: Aksharas) -> list[tuple[str, str]]:
    """A compound longer than a line, divided between aksharas with a hyphen, as printed books do."""
    units = aksharas(word)
    if "".join(units) != word:
        units = _LATIN_SYLLABLE.findall(word)
    runs: list[tuple[str, str]] = []
    piece, used = "", 0.0
    for unit in units:
        width = shaper.width(unit)
        if piece and used + width > _LINE - 1:
            runs += [("text", piece + "-"), ("break", "")]
            piece, used = "", 0.0
        piece, used = piece + unit, used + width
    return [*runs, ("text", piece)]


def _strings(data: Any) -> list[str]:
    if isinstance(data, str):
        return [data]
    values = data.values() if isinstance(data, dict) else data if isinstance(data, list | tuple) else []
    return [s for value in values for s in _strings(value)]


def _drawable(text: str, shaper: Aksharas, undrawn: set[str]) -> str:
    """Replace what no font can draw (emoji, other scripts) by its Unicode number, visibly."""
    def number(char: str) -> str:
        if char.isspace():
            return " "
        if shaper.can_draw(char):
            return char
        undrawn.add(char)
        return f"[U+{ord(char):04X}]"

    out, at = [], 0
    for found in re.finditer(r"[\u0900-\u097f\u200c\u200d\u1cd0-\u1cf9\ua8e0-\ua8f1]+|[^\W\d_][\u0300-\u036f]+", text):
        out += map(number, text[at:found.start()])
        out += (a if shaper.can_draw(a) else "".join(map(number, a)) for a in aksharas(found.group()))
        at = found.end()
    return "".join([*out, *map(number, text[at:])])

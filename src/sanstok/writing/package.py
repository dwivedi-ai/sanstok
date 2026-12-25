"""The lasting package: one folder that a stranger can open and understand a hundred years from now."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any

from ..contracts import Bi, Piece
from . import dates, files, page, pdf, store
from .document import Document, build, day_of
from .errors import PdfUnavailable, StorageError
from .latin import has_devanagari

READ_ME = "0-READ-ME.txt"
TEXT = "text.txt"
COMPLETE = "complete.txt"
PAGE = "page.html"
PRINT = "page.pdf"
FACTS = "about.json"
SUMS = "SHA256SUMS.txt"
_COPIES = {"separated": "text-words-separated.txt", "latin": "text-latin-letters.txt"}

KEEP_COPIES = Bi(
    hi="इस फ़ोल्डर की कम से कम तीन प्रतियाँ रखिए: अलग-अलग जगहों पर, और एक ऐसी जो इंटरनेट से जुड़ी न हो। "
       "साल में दो बार जाँचिए कि फ़ाइलें ठीक हैं।",
    en="Keep at least three copies of this folder, in different places, one of them offline. "
       "Check twice a year that the files are undamaged.")


def export(piece_id: str, dest: str | os.PathLike[str]) -> Path:
    """Make the package inside `dest` and return its folder. An earlier package is never overwritten."""
    piece = store.get(piece_id)
    document = build(piece)
    try:
        target = Path(dest).expanduser()
        target.mkdir(parents=True, exist_ok=True)
        making = target / files.temporary_name()
        making.mkdir()
        try:
            _fill(making, document)
            package = _free_name(target, f"{piece_id}-v{piece.version}")
            os.rename(making, package)
        except BaseException:
            shutil.rmtree(making, ignore_errors=True)
            raise
        files.sync_folder(target)
        return package
    except OSError:
        raise StorageError from None


def check_package(folder: str | os.PathLike[str]) -> list[str]:
    """Names of files that are damaged or missing. An empty list means everything is as it was made."""
    folder, wrong = Path(folder), []
    try:
        lines = (folder / SUMS).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return [SUMS]
    for line in lines:
        digest, _, name = line.partition("  ")
        if not name or Path(name).name != name:
            return [SUMS]
        try:
            if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
                wrong.append(name)
        except OSError:
            wrong.append(name)
    return wrong


def cautions(piece: Piece) -> list[Bi]:
    """What the writer should think about before giving a copy to others."""
    found = []
    if piece.licence:
        found.append(Bi(hi="खुला लाइसेंस एक बार देने के बाद वापस नहीं लिया जा सकता।",
                        en="An open licence cannot be taken back once it is given."))
    if piece.kind in ("journal", "letter", "memoir"):
        found.append(Bi(hi="अगर इसमें जीवित लोगों के नाम हैं, तो किसी को देने से पहले सोच लीजिए।",
                        en="If living people are named here, think it over before giving it to anyone."))
    return found


def _free_name(folder: Path, name: str) -> Path:
    package, n = folder / name, 1
    while package.exists():
        n += 1
        package = folder / f"{name}-{n}"
    return package


def _fill(folder: Path, document: Document) -> None:
    left_out = list(document.left_out)

    def write(name: str, text: str) -> None:
        files.write_new(folder / name, text.encode(), 0o644)

    write(TEXT, document.piece.text)
    for section_id, name in _COPIES.items():
        section = document.section(section_id)
        if section:
            write(name, section.body)
    write(PAGE, page.render(document))
    try:
        undrawn = pdf.make(document, folder / PRINT)
        if undrawn:
            left_out.append(Bi(
                hi=f"PDF में {len(undrawn)} तरह के चिह्न नहीं छप सके (जैसे इमोजी या दूसरी लिपियाँ); उनकी जगह यूनिकोड संख्या "
                   "छपी है। बाकी फ़ाइलों में वे ठीक हैं।",
                en=f"The PDF could not draw {len(undrawn)} kind{'s' if len(undrawn) > 1 else ''} of character (such as emoji or other scripts) and "
                   "shows their Unicode numbers instead. They are intact in the other files."))
        if pdf.copies_back(folder / PRINT, document.piece.text) is False:
            left_out.append(Bi(hi="PDF से पाठ की नकल ठीक नहीं निकलती। नकल के लिए text.txt लीजिए।",
                               en="Text copied out of the PDF is not reliable. Copy from text.txt instead."))
    except PdfUnavailable:                         # the writer learns why from pdf_problem()
        left_out.append(Bi(hi="इस फ़ोल्डर में PDF नहीं है, क्योंकि बनाते समय वह बन नहीं सका।",
                           en="This folder has no PDF, because it could not be made at the time."))
    write(COMPLETE, _complete(document, left_out))
    write(FACTS, json.dumps(_facts(document, left_out), ensure_ascii=False, indent=2) + "\n")
    names = sorted(p.name for p in folder.iterdir())
    write(READ_ME, _read_me(document, names, left_out))
    sums = [f"{hashlib.sha256((folder / name).read_bytes()).hexdigest()}  {name}\n" for name in sorted([READ_ME, *names])]
    write(SUMS, "".join(sums))
    files.sync_folder(folder)


# ------------------------------------------------------------------ plain text and data

def _complete(document: Document, left_out: list[Bi]) -> str:
    out = [document.title, "=" * max(8, len(document.title)), document.date_line, "", *_rows(document.facts)]
    for section in document.sections:
        heading = f"{section.heading.hi} · {section.heading.en}"
        out += ["", "", heading, "-" * len(heading)]
        if section.note:
            out += [f"({section.note.hi}", f" {section.note.en})", ""]
        if section.body:
            out.append(section.body.rstrip("\r\n"))
        out += [f"{g.word.deva} ({g.word.iast}) — {'; '.join(filter(None, [g.meaning.hi, g.meaning.en]))}" for g in section.glosses]
    out += ["", "", *([document.closing_line, ""] if document.closing_line else []), *_rows(document.closing)]
    for note in left_out:
        out += ["", note.hi, note.en]
    return "\n".join(out) + "\n"


def _rows(rows: list[tuple[Bi, Bi]]) -> list[str]:
    out = []
    for label, value in rows:
        both = value.hi if value.hi == value.en else f"{value.hi} / {value.en}"
        out.append(f"{label.hi} · {label.en}: {both}")
    return out


def _facts(document: Document, left_out: list[Bi]) -> dict[str, Any]:
    piece = document.piece
    day = day_of(piece.created)
    era = dates.shaka(day)
    facts = piece.model_dump(exclude={"text"})
    facts |= {
        "date_common_era": day.isoformat(),
        "date_shaka": {"year": era.year, "month": era.month, "day": era.day, "calendar": "Indian national calendar"},
        "left_out": [note.model_dump() for note in left_out],
        "text_file": TEXT, "language": "Sanskrit (sa)", "encoding": "Unicode, UTF-8"}
    return {k: v for k, v in facts.items() if v not in ("", [], None)}


# ------------------------------------------------------------------ the note for a stranger

_FILES = {
    TEXT: Bi(hi="पाठ, ठीक वैसा ही जैसा लिखा गया", en="the text, exactly as written"),
    _COPIES["separated"]: Bi(hi="वही पाठ देवनागरी में, हर शब्द अलग (प्रोग्राम ने अलग किए; गलती संभव है)",
                             en="the same text in Devanagari, every word separated (by a program; it can be wrong)"),
    _COPIES["latin"]: Bi(hi="वही पाठ, रोमन अक्षरों में (IAST पद्धति)", en="the same text in Latin letters (the IAST system)"),
    COMPLETE: Bi(hi="सब कुछ एक सादी फ़ाइल में: जानकारी, पाठ, अर्थ, अनुवाद", en="everything in one plain file: facts, text, notes, translations"),
    PAGE: Bi(hi="पढ़ने के लिए पन्ना; किसी भी वेब ब्राउज़र में खुलता है", en="a page for reading; opens in any web browser"),
    PRINT: Bi(hi="छापने के लिए पन्ने", en="pages for printing"),
    FACTS: Bi(hi="यही जानकारी कंप्यूटर प्रोग्रामों के लिए", en="the same facts for computer programs"),
}


def _script(text: str) -> str:
    if has_devanagari(text):
        return ("It is written here in the Devanagari script, from left to right.\n"
                "The sign । ends a sentence or half a verse; ॥ ends a verse or a section.")
    return ("The author typed it in Latin letters, from left to right; its usual script is Devanagari.\n"
            "The sign | ends a sentence or half a verse; || ends a verse or a section.")


def _read_me(document: Document, names: list[str], left_out: list[Bi]) -> str:
    piece = document.piece
    by_en, by_hi = (f" by {piece.author}", f"लेखक: {piece.author}।") if piece.author else ("", "")
    licence_en = (f"The author has given this licence: {piece.licence}" if piece.licence else
                  "The author has not chosen a licence. Ask the author or their heirs before publishing it.")
    licence_hi = (f"लेखक ने यह लाइसेंस दिया है: {piece.licence}" if piece.licence else
                  "लेखक ने कोई लाइसेंस नहीं चुना है। छापने से पहले लेखक या उनके वारिसों से पूछिए।")
    helped_en = "\nPart of it was drafted with the help of a computer program.\n" if piece.helped else ""
    helped_hi = "\nइसका कुछ भाग कंप्यूटर प्रोग्राम की सहायता से लिखा गया है।\n" if piece.helped else ""
    files_en = "\n".join(f"  {name:26} {_FILES[name].en}" for name in _FILES if name in names)
    files_hi = "\n".join(f"  {name:26} {_FILES[name].hi}" for name in _FILES if name in names)
    missing_en = "".join(f"\n{note.en}\n" for note in left_out)
    missing_hi = "".join(f"\n{note.hi}\n" for note in left_out)
    day = day_of(piece.created)
    return f"""READ ME FIRST
(हिंदी नीचे है)

This folder holds one piece of writing in Sanskrit{by_en}.
Title: {document.title}
Written: {dates.common_era(day).en}; {dates.shaka_era(day).en}
{helped_en}
Sanskrit is an old language of India. {_script(piece.text)}

THE FILES
{files_en}

If you can open only one file, open {TEXT}. If any two files disagree, {TEXT} is right.
{missing_en}
HOW THE FILES ARE STORED
The .txt, .html and .json files are plain text in Unicode, in the encoding called UTF-8.
The .pdf file, if there is one, is made to the archival standards PDF/A-2a (ISO 19005-2) and PDF/UA-1 (ISO 14289-1).
Nothing here needs the internet.

HOW TO SEE WHETHER A FILE IS DAMAGED
{SUMS} lists a fingerprint (SHA-256) for every file. On most computers this command compares them:
  sha256sum -c {SUMS}
A changed fingerprint means the file has changed. Take a good one from another copy.

{KEEP_COPIES.en}

MAY I COPY IT?
{licence_en}

----------------------------------------------------------------------

पहले इसे पढ़िए

इस फ़ोल्डर में संस्कृत में लिखी एक रचना है। {by_hi}
शीर्षक: {document.title}
लिखने की तिथि: {dates.common_era(day).hi}; {dates.shaka_era(day).hi}
{helped_hi}
फ़ाइलें
{files_hi}

एक ही फ़ाइल खोल सकें तो {TEXT} खोलिए। किन्हीं दो फ़ाइलों में अंतर हो तो {TEXT} को सही मानिए।
{missing_hi}
फ़ाइलें कैसे रखी गई हैं
.txt, .html और .json फ़ाइलें यूनिकोड (UTF-8) में सादा पाठ हैं। PDF हो तो वह लंबे समय तक रखने के मानक PDF/A-2a के अनुसार बनी है।
किसी फ़ाइल के लिए इंटरनेट नहीं चाहिए।

फ़ाइल ख़राब हुई है या नहीं, यह कैसे जानें
{SUMS} में हर फ़ाइल की पहचान-संख्या (SHA-256) है। अधिकतर कंप्यूटरों पर यह आदेश मिलान कर देता है:
  sha256sum -c {SUMS}
संख्या न मिले तो फ़ाइल बदल गई है। दूसरी प्रति से सही फ़ाइल ले लीजिए।

{KEEP_COPIES.hi}

क्या इसकी नकल की जा सकती है?
{licence_hi}
"""

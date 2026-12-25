"""What goes into a lasting copy, before it takes the shape of plain text, a web page or a PDF."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime

from ..contracts import Bi, Gloss, Piece
from . import dates
from .latin import count_syllables, count_words, has_devanagari, to_latin

KINDS = {
    "journal": Bi(hi="दैनन्दिनी", en="Journal page"), "letter": Bi(hi="पत्र", en="Letter"),
    "story": Bi(hi="कथा", en="Story"), "essay": Bi(hi="निबंध", en="Essay"),
    "speech": Bi(hi="भाषण", en="Speech"), "memoir": Bi(hi="संस्मरण", en="Memoir"),
    "teaching": Bi(hi="शिक्षा-ग्रंथ", en="Teaching text"), "verse": Bi(hi="पद्य", en="Verse"),
    "sample": Bi(hi="समयबद्ध अभ्यास", en="Timed practice"),
}
NOT_SEPARATED = Bi(hi="इस प्रति में शब्द अलग करके नहीं दिए गए हैं। पाठ केवल वैसा ही है जैसा लिखा गया था।",
                   en="This copy has no version with the words separated. The text is given only as it was written.")
SEPARATED_BY_PROGRAM = Bi(
    hi="यहाँ जुड़े हुए शब्दों को एक कंप्यूटर प्रोग्राम ने अलग किया है। इसमें गलती हो सकती है; मूल पाठ ही प्रमाण है।",
    en="Here a computer program has separated the joined words. It can be wrong; the text as written is the authority.")


@dataclass(frozen=True)
class Section:
    id: str                                        # text, separated, latin, glosses, explanation, hi, en
    heading: Bi
    lang: str                                      # sa, sa-Latn, hi, en, or und when not known
    body: str = ""
    glosses: list[Gloss] = field(default_factory=list)
    note: Bi | None = None


@dataclass(frozen=True)
class Document:
    piece: Piece
    title: str
    facts: list[tuple[Bi, Bi]]                     # label, value
    date_line: str                                 # the date in Sanskrit
    sections: list[Section]
    closing_line: str                              # इति ... in Sanskrit, only for a Devanagari title
    closing: list[tuple[Bi, Bi]]
    left_out: list[Bi]                             # what is missing and why

    def section(self, section_id: str) -> Section | None:
        return next((s for s in self.sections if s.id == section_id), None)


def same(text: str) -> Bi:
    """The writer's own words: shown once, whatever the reader's language."""
    return Bi(hi=text, en=text)


def build(piece: Piece, separate: Callable[[str], str | None] | None = None) -> Document:
    left_out: list[Bi] = []
    separated = (separate or words_separated)(piece.text)
    if separated is None:
        left_out.append(NOT_SEPARATED)
    return Document(
        piece=piece, title=piece.title.strip() or KINDS[piece.kind].hi, facts=_facts(piece),
        date_line=dates.in_sanskrit(day_of(piece.created)),
        sections=[s for s in _sections(piece, separated) if s.body.strip() or s.glosses],
        closing_line=f"इति {piece.title.strip()} ।" if has_devanagari(piece.title) else "",
        closing=_closing(piece), left_out=left_out)


def day_of(stamp: str) -> date:
    try:
        return datetime.fromisoformat(stamp).date()
    except ValueError:                             # typed by hand in a form we cannot read
        return datetime.now().date()


def _facts(piece: Piece) -> list[tuple[Bi, Bi]]:
    day = day_of(piece.created)
    status = Bi(hi=" (मसौदा, अभी पूरा नहीं)", en=" (draft, not finished)") if piece.status == "draft" else same("")
    kind = KINDS[piece.kind]
    facts = [
        (Bi(hi="लेखक", en="Author"), same(piece.author)),
        (Bi(hi="स्थान", en="Place"), same(piece.place)),
        (Bi(hi="दिनांक", en="Date"), dates.common_era(day)),
        (Bi(hi="शक संवत्", en="Indian era"), dates.shaka_era(day)),
        (Bi(hi="विक्रम तिथि (लेखक के अनुसार)", en="Vikrama date (as the author gives it)"), same(piece.vikrama_date)),
        (Bi(hi="किसके लिए", en="For whom"), same(piece.audience)),
        (Bi(hi="विषय और उद्देश्य", en="About what, and why"), same(piece.purpose)),
        (Bi(hi="रूप", en="Form"), Bi(hi=kind.hi + status.hi, en=kind.en + status.en)),
    ]
    return [(label, value) for label, value in facts if value.en.strip()]


def _sections(piece: Piece, separated: str | None) -> list[Section]:
    deva = has_devanagari(piece.text)
    return [
        Section("text", Bi(hi="मूल पाठ", en="The text, as written"), "sa" if deva else "sa-Latn", piece.text),
        Section("separated", Bi(hi="अलग-अलग शब्दों में", en="With the words separated"), "sa", separated or "",
                note=SEPARATED_BY_PROGRAM),
        Section("latin", Bi(hi="रोमन अक्षरों में (IAST)", en="In Latin letters (IAST)"), "sa-Latn",
                to_latin(piece.text) if deva else ""),
        Section("glosses", Bi(hi="कठिन शब्द, नाम और स्थान", en="Hard words, names and places"), "sa",
                glosses=piece.glosses),
        Section("explanation", Bi(hi="लेखक की अपनी व्याख्या", en="The author's own explanation"),
                "und", piece.explanation),
        Section("hi", Bi(hi="हिंदी अनुवाद", en="Hindi translation"), "hi", piece.translation_hi),
        Section("en", Bi(hi="अंग्रेज़ी अनुवाद", en="English translation"), "en", piece.translation_en),
    ]


def _closing(piece: Piece) -> list[tuple[Bi, Bi]]:
    words, syllables = count_words(piece.text), count_syllables(piece.text)
    d = dates.deva_digits
    closing = [
        (Bi(hi="रचना", en="Work"), same(piece.title.strip())),
        (Bi(hi="लेखक", en="Author"), same(piece.author)),
        (Bi(hi="संस्करण", en="Version"), same(f"{d(piece.version)} ({piece.version})")),
        (Bi(hi="लंबाई", en="Length"), Bi(hi=f"{d(words)} शब्द, {d(syllables)} अक्षर",
                                         en=f"{words} words, {syllables} syllables")),
        (Bi(hi="अनुमति (लाइसेंस)", en="Licence"), same(piece.licence)),
        (Bi(hi="सहायता", en="Help"), Bi(hi="इसका कुछ भाग कंप्यूटर प्रोग्राम की सहायता से लिखा गया है।",
                                        en="Part of this was drafted with the help of a computer program.")
         if piece.helped else same("")),
    ]
    return [(label, value) for label, value in closing if value.en.strip()]


def words_separated(text: str) -> str | None:
    """The text with sandhi undone between words, or None when no reader is available to do it."""
    try:
        from ..reader import read

        reading = read(text)
    except ImportError:
        return None
    except Exception:                              # a copy for later readers must not fail with the reader
        logging.getLogger(__name__).warning("The reader could not separate the words of a piece.")
        return None
    words = sorted((w for s in reading.sentences for w in s.words), key=lambda w: (w.start, w.index))
    if not words:
        return None
    out, at = [], 0
    for word in words:
        out.append(_between(text[at:word.start]) if word.start > at else " " if at else "")
        out.append(word.text.deva)
        at = max(at, word.end)
    return "".join(out) + text[at:]


def _between(gap: str) -> str:
    """Keep punctuation and line breaks; words that were written together get a space."""
    return gap if gap.strip() or "\n" in gap else " "

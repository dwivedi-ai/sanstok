"""What the API adds to `writing`: short lists, search, and the page that asks whether a piece is ready to last."""

from __future__ import annotations

import unicodedata
from typing import Any, Literal

from ..contracts import Bi, Piece
from .parts import part
from .shapes import PieceCard, Readiness

writing, latin = part("writing"), part("writing.latin")
_START = 90


def _bi(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


def card(piece: Piece, where: Literal["pieces", "trash"] = "pieces") -> PieceCard:
    start = " ".join(piece.text[:_START * 3].split())
    if len(start) > _START:
        start = start[:_START].rsplit(" ", 1)[0] + " …"
    return PieceCard(id=piece.id, kind=piece.kind, title=piece.title, start=start, status=piece.status, created=piece.created,
                     updated=piece.updated, words=latin.count_words(piece.text), version=piece.version, where=where)


def trash() -> list[Piece]:
    """The pieces in the trash folder, the last changed first."""
    return writing.list_trash()


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.casefold()) if not 0x300 <= ord(c) <= 0x36F)


def fits(piece: Piece, q: str) -> bool:
    """Every word of the search stands somewhere in the piece or in what is said about it."""
    whole = _plain("\n".join((piece.title, piece.text, piece.audience, piece.purpose, piece.place, piece.translation_hi, piece.translation_en,
                              piece.explanation)))
    return all(word in whole for word in _plain(q).split())


ORDER: dict[str, Any] = {
    "updated": (lambda p: p.updated, True), "created": (lambda p: p.created, True), "title": (lambda p: _plain(p.title), False),
}

# What helps a stranger understand the piece long from now, the most important first.
_READY: list[tuple[str, Bi, Bi, bool]] = [
    ("text", _bi("पाठ", "The text"), _bi("इसके बिना रखने को कुछ नहीं।", "Without it there is nothing to keep."), True),
    ("title", _bi("शीर्षक", "Title"), _bi("इसी नाम से लोग इसे खोजेंगे।", "People will look for it by this name."), False),
    ("author", _bi("लेखक का नाम", "Author"), _bi("ताकि सौ साल बाद भी पता रहे कि यह किसने लिखा।", "So that it is known, even in a hundred years, who wrote it."), False),
    ("place", _bi("जगह", "Place"), _bi("कहाँ लिखा गया।", "Where it was written."), False),
    ("audience", _bi("किसके लिए", "For whom"), _bi("आगे पढ़ने वाला समझ सके कि आप किससे बात कर रहे थे।", "Later readers will understand whom you were speaking to."), False),
    ("purpose", _bi("किस बारे में और क्यों", "About what, and why"), _bi("दो वाक्य काफ़ी हैं।", "Two sentences are enough."), False),
    ("translation_hi", _bi("हिंदी अनुवाद", "Hindi translation"), _bi("जो संस्कृत नहीं जानते, वे भी पढ़ सकें।", "So that those who know no Sanskrit can read it too."), False),
    ("translation_en", _bi("अंग्रेज़ी अनुवाद", "English translation"), _bi("दूर के पाठकों के लिए।", "For readers far away."), False),
    ("glosses", _bi("कठिन शब्दों के अर्थ", "Notes on hard words"), _bi("नए या कम चलने वाले शब्द, जो शब्दकोशों में न मिलें।", "New or rare words that dictionaries may not have."), False),
    ("explanation", _bi("आपकी अपनी व्याख्या", "Your own explanation"), _bi("जो आप कहना चाहते थे, अपने शब्दों में।", "What you wanted to say, in your own words."), False),
    ("licence", _bi("लाइसेंस", "Licence"), _bi("यह बताता है कि दूसरे इसकी नकल कर सकते हैं या नहीं। न चुनना भी ठीक है।",
                                               "It says whether others may copy it. Choosing none is fine too."), False),
]


def readiness(piece: Piece) -> list[Readiness]:
    def filled(name: str) -> bool:
        value = getattr(piece, name)
        return bool(value.strip() if isinstance(value, str) else value)
    return [Readiness(field=name, title=title, why=why, filled=filled(name), needed=needed) for name, title, why, needed in _READY]

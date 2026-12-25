"""Reading Sanskrit: cutting a text into words, undoing sandhi, and saying what each word can be."""

from __future__ import annotations

from ..contracts import Token
from .analysis import Standing, analyse, standing
from .reading import read
from .tokens import pieces

__all__ = ["Standing", "analyse", "build", "read", "standing", "tokenize", "warm"]


def tokenize(text: str) -> list[Token]:
    """The text cut into words, spaces, punctuation, digits and other signs. Joined again, the pieces are the text exactly."""
    return pieces(text)


def build(progress=None) -> None:
    """Make data/reader.msgpack from the corpus."""
    from .make import build as run
    run(progress or (lambda say, share: None))


def warm() -> None:
    """Open everything the first question would have to wait for."""
    read("रामः वनं गच्छति।")

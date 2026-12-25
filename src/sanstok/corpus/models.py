"""What the corpus hands out."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from ..contracts import Bi, Features, Pos, Source
from .works import Genre, Period

Register = Literal["prose", "verse"]


@dataclass(frozen=True, slots=True)
class CorpusWord:
    form: str                                     # SLP1, as it stands alone: rAmaH even where the text has rAmo
    lemma: str                                    # SLP1, the DCS word with our nasals: tatas, mahant, saNgam
    lemma_id: int                                 # DCS id; tells homonyms apart
    features: Features                            # read corpus.tags for what DCS leaves open
    member: bool                                  # an earlier member of a compound: form is the bare stem
    start: int | None                             # place in the SLP1 text; neighbours that melted together overlap by one
    end: int | None
    seen: bool                                    # the printed letters confirm the form; else only DCS's program says so


@dataclass(frozen=True, slots=True)
class Work:
    id: int
    title: Bi
    author: Bi | None                             # traditional attribution; None when unknown or many
    genre: Genre
    period: Period
    register: Literal["prose", "verse", "mixed"]
    verse_share: float
    lines: int
    words: int


@dataclass(frozen=True, slots=True)
class CorpusExample:
    """A line of a real text. DCS has no translations: whoever shows it must supply the meaning."""
    id: int                                       # DCS sentence id
    text: str                                     # SLP1, sandhi as in the source
    words: tuple[CorpusWord, ...]
    hits: tuple[int, ...]                         # which words show the lemma that was asked for
    work: Work
    location: str                                 # "Hitop, 1, 5.2": chapter, stanza or paragraph, line, all as DCS counts
    period: Period
    register: Register
    score: int                                    # higher reads better for a beginner

    @property
    def source(self) -> Source:
        return Source(id="dcs", where=self.location)


@dataclass(frozen=True, slots=True)
class GoldSentence:
    """An analysed line, for tests. DCS's analysis is good but not perfect; see the module description for its error rate."""
    id: int
    text: str
    words: tuple[CorpusWord, ...]
    work: Work
    location: str
    register: Register
    complete: bool                                # False: DCS lost words of this line, or its letters are damaged


@dataclass(frozen=True, slots=True)
class Homonym:
    """One DCS dictionary word. The class in `grammar` is reliable for nouns, not for bare roots."""
    id: int
    lemma: str                                    # nasals as in text.normalize: saNgam
    dcs: str                                      # as DCS spells it: saMgam
    pos: Pos
    grammar: str                                  # "m", "adj", "1.P."
    prefixes: str
    gloss: str
    count: int

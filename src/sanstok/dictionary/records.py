"""What the source readers hand to the merger: one `Row` per source row, not yet an entry."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, NamedTuple

from ..text import normalize


class VerbKey(NamedTuple):
    """What makes two verb rows the same word."""
    root: str
    gana: int
    prefixes: tuple[str, ...] = ()
    derived: str = ""


@dataclass(slots=True)
class RawSense:
    en: str
    hi: str = ""
    usage: str = ""
    count: int = 0                                  # how often the corpus uses the word in this sense, 0 = unknown
    where: str = ""
    src: str = ""
    terms: tuple[str, ...] = ()                     # extra English words that should find it
    hi_by: str = ""
    examples: tuple[dict[str, Any], ...] = ()
    note: dict[str, str] | None = None
    case_note: dict[str, str] | None = None
    id: str = ""
    reviewed: bool = False


@dataclass(slots=True)
class Row:
    src: str                                        # key in content/sources/dictionary.yaml
    ref: str                                        # its place in the source
    lemma: str                                      # SLP1
    pos: str
    senses: list[RawSense] = field(default_factory=list)
    genders: tuple[str, ...] = ()
    feminine: str = ""
    only_number: int | None = None
    klass: str = ""
    verb: VerbKey | None = None
    upadesha: str = ""
    padas: tuple[str, ...] = ()
    parts: tuple[str, ...] = ()                     # lemmas of compound members
    synonyms: tuple[str, ...] = ()                  # lemmas
    related: tuple[str, ...] = ()                   # lemmas or ids
    root: str = ""                                  # the root a noun comes from
    id: str = ""                                    # given only by our own words
    level: int | None = None
    false_friend: dict[str, str] | None = None
    near: tuple[dict[str, str], ...] = ()           # our own words: {id, hi, en}, a neighbour and how it differs
    topics: tuple[str, ...] = ()
    spelled: str = ""                               # the lemma as the source writes it, where ours is another shape of the stem
    count: int = 0                                  # sense-tagged corpus occurrences of this very row

    def __post_init__(self) -> None:
        """One spelling for one word, whatever the source writes: saNkzepa, but saMskfta."""
        self.lemma, self.feminine, self.id = normalize(self.lemma), normalize(self.feminine), normalize(self.id)

    @property
    def family(self) -> str:
        """Rows are merged only within one family."""
        return "n" if self.pos in ("n", "name") else self.pos

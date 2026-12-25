"""From an inflected noun back to its stem, by its ending alone.

The table is made by declining model words with the form engine, and every answer is declined again before it counts, so no
ending is written here by hand. Used for names, for last members of compounds in a new gender, and for dictionary words
whose forms no index has.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from functools import lru_cache
from typing import NamedTuple

from .. import forms
from ..contracts import NominalSpec
from ..sandhi.edges import with_plain_n
from ..text.sounds import VOWELS
from . import names

# (model stem, genders, letters of the stem that belong to the pattern). None holds r or z, which would change an n.
_MODELS = (
    ("bAla", "mn", 1), ("latA", "f", 1), ("kavi", "m", 1), ("mati", "f", 1), ("Suci", "n", 1), ("sADu", "m", 1), ("Denu", "f", 1),
    ("maDu", "n", 1), ("nadI", "f", 1), ("vaDU", "f", 1), ("dAtf", "m", 1), ("mAtf", "f", 1), ("Atman", "m", 2), ("nAman", "n", 2),
    ("balin", "mn", 2), ("DImat", "mn", 2), ("Danavat", "mn", 2), ("candramas", "m", 2), ("manas", "n", 2), ("jyotis", "n", 2),
    ("Danus", "n", 2), ("gacCat", "mn", 2), ("marut", "m", 1), ("saMpad", "f", 1), ("vAc", "f", 1),
)
_ADJECTIVE = {"Suci", "balin", "DImat", "Danavat", "gacCat"}


class Reading(NamedTuple):
    stem: str
    gender: str
    case: int
    number: int


@lru_cache(maxsize=1)
def _table() -> dict[str, list[tuple[str, str, int, int]]]:
    """Ending -> (ending of the stem, gender, case, number)."""
    table: dict[str, list[tuple[str, str, int, int]]] = {}
    for stem, genders, size in _MODELS:
        spec = NominalSpec(stem=stem, pos="adj" if stem in _ADJECTIVE else "n", genders=list(genders))
        base = stem[:-size]
        for gender in genders:
            for case in range(1, 9):
                for number in (1, 2, 3):
                    for form in forms.decline_cell(spec, gender, case, number):
                        if form.text.slp1.startswith(base):
                            row = (stem[-size:], gender, case, number)
                            rows = table.setdefault(form.text.slp1[len(base):], [])
                            if row not in rows:
                                rows.append(row)
    return table


def possible_stems(word: str, wanted: Callable[[Reading], object]) -> Iterator[Reading]:
    """Every stem that could have this form. `wanted` sorts out the stems of no interest first: declining a stem to make sure
    is slow, and the form engine remembers its whole table."""
    table = _table()
    longest = max(map(len, table))
    for size in range(min(longest, len(word) - 1), -1, -1):
        cut = len(word) - size
        for ending in {word[cut:], *(w[cut:] for w in with_plain_n(word) if w[:cut] == word[:cut])}:
            for stem_end, gender, case, number in table.get(ending, ()):
                stem = word[:cut] + stem_end
                if len(stem) < 3 or cut and word[cut - 1] in VOWELS and stem_end[0] in VOWELS and not names.genders(stem):     # mumbaI
                    continue
                reading = Reading(stem, gender, case, number)
                if wanted(reading) and _has_form(stem, gender, case, number, word):
                    yield reading


@lru_cache(maxsize=5_000)
def _has_form(stem: str, gender: str, case: int, number: int, word: str) -> bool:
    spec = NominalSpec(stem=stem, pos="adj", genders=["m", "f", "n"])
    if gender == "f":
        spec = NominalSpec(stem=stem, pos="n", genders=["f"])
    try:
        return any(f.text.slp1 == word for f in forms.decline_cell(spec, gender, case, number))
    except Exception:                                        # a stem that the engine has no pattern for
        return False

"""What was meant by plain Latin letters: "ramah" can be रामः or रमः, and is hardly ever रमह. `text` lists all the spellings
that are possible; here those that are words come first, the commonest before the rest."""

from __future__ import annotations

import math
import re
from typing import Any

from .errors import note
from .parts import part

dictionary, forms_of, text = part("dictionary"), part("learn.words"), part("text")
MOST = 40
_RARE = 60000                                      # the place in the list of common words of one that is not in it


def meant(typed: str) -> list[str]:
    """In SLP1. Of several words the likeliest of each stand together first, then one word at a time is exchanged."""
    words = [found for w in typed.split() if (found := _with_marks(w))]
    if not words:
        return text.readings(typed)
    best = [options[0] for options in words]
    swapped = (" ".join([*best[:at], options[n], *best[at + 1:]]) for n in range(1, MOST) for at, options in enumerate(words) if n < len(options))
    return list(dict.fromkeys([" ".join(best), *swapped]))[:MOST]


def _with_marks(token: str) -> list[str]:
    """The options for one word, with the comma or full stop that stood beside it."""
    before, word, after = re.fullmatch(r"([^\w']*)(.*?)([^\w']*)", token, re.DOTALL).groups()     # type: ignore[union-attr]
    return [before + option + after for option in _ordered(text.readings(word))] if word else []


def _ordered(spellings: list[str]) -> list[str]:
    costs: list[tuple[float, str]] = []
    try:
        for place, spelling in enumerate(spellings):
            if known := forms_of.readings(spelling):
                costs.append((min(_cost(r) for r in known) + place / 10, spelling))
    except Exception as problem:                   # without the dictionary the order of `text` has to do
        note(problem)
        return spellings
    return list(dict.fromkeys([*(s for _, s in sorted(costs)), *spellings]))


def _cost(reading: Any) -> float:
    """The weights were tried on 450 words of the lessons without their marks: the word that was meant stands first for 86 of
    100, and for 46 of 100 when nothing is looked up."""
    entry = dictionary.get(reading.entry_id)
    return math.log10(entry.rank or _RARE if entry else _RARE) + 3 * (1 - reading.score)

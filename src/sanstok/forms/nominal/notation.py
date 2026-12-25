"""The small notation in which every table of endings is written.

A table has one line per case (nominative ... locative, vocative) and three cells per line,
separated by "|". A cell holds the permitted forms, usual first, separated by "/":

    ~a+sya 7.1.12        shape of the stem + ending, then the rules that made them so
    ~                    the unchanging part of the stem
    ^                    the weakest shape of the stem (vidvas: viduz)
    =                    the same as the cell above
    1                    the same as the nominative of that number
    -                    no such form
    !usual !rare         status, where it is not "first is usual, the rest are permitted"
    #name                a note to the reader, defined in `texts.NOTES`

Final s and r are written as such; they become visarga when the word is finished.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import lru_cache


@dataclass(frozen=True, slots=True)
class Recipe:
    stem: str
    ending: str
    rules: tuple[str, ...] = ()
    status: str = ""
    note: str = ""


Cells = dict[tuple[int, int], tuple[Recipe, ...]]


def _recipe(text: str) -> Recipe:
    shape, *marks = text.split()
    stem, _, ending = shape.partition("+")
    return Recipe(
        stem, ending,
        tuple(m for m in marks if m[0].isdigit()),
        next((m[1:] for m in marks if m[0] == "!"), ""),
        next((m[1:] for m in marks if m[0] == "#"), ""),
    )


@lru_cache(maxsize=None)
def parse(table: str) -> Cells:
    cells: Cells = {}
    lines = [line for line in table.strip().splitlines() if line.strip()]
    for case, line in enumerate(lines, 1):
        for number, cell in enumerate(line.split("|"), 1):
            cell = cell.strip()
            if cell == "=":
                cells[case, number] = cells[case - 1, number]
            elif cell == "1":
                cells[case, number] = cells[1, number]
            elif cell == "-":
                cells[case, number] = ()
            else:
                cells[case, number] = tuple(_recipe(x) for x in cell.split(" / "))
    return cells


def fill(table: str, base: str, weak: str = "", weak_rules: tuple[str, ...] = ()) -> Cells:
    """Put a stem into a table."""
    def one(r: Recipe) -> Recipe:
        rules = weak_rules + r.rules if "^" in r.stem else r.rules
        return replace(r, stem=r.stem.replace("~", base).replace("^", weak), rules=rules)

    return {key: tuple(one(r) for r in options) for key, options in parse(table).items()}


def merge(first: Cells, second: Cells, status: str = "", note: str = "") -> Cells:
    """Both sets of forms, those of `first` in front; a form found in both is kept once."""
    out = dict(first)
    for key, options in second.items():
        have = {(r.stem, r.ending) for r in first.get(key, ())}
        extra = tuple(replace(r, status=status or r.status, note=note or r.note)
                      for r in options if (r.stem, r.ending) not in have)
        out[key] = first.get(key, ()) + extra
    return out

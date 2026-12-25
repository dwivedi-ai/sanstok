"""Rebuilds nouns.txt: the nouns in -a and -ti that a root can form and that the Digital Corpus of Sanskrit records.

    uv run --no-sync python -m sanstok.forms.build_nouns data/sources/dcs-lookup/dictionary.csv

The rules let every root form such nouns; only some are words. Source: O. Hellwig, Digital Corpus of Sanskrit, CC BY 4.0.
Takes about two minutes.
"""

from __future__ import annotations

import csv
import sys
from collections.abc import Iterator
from itertools import product
from pathlib import Path

from vidyut.lipi import Scheme, transliterate

from . import engine, roots
from .engine import Verb

PREFIXES = ("pra", "parA", "apa", "sam", "anu", "ava", "nis", "dus", "vi", "A", "ni", "aDi", "ati", "su", "ud", "aBi",
            "prati", "pari", "upa")
SUFFIXES = {"m": ("GaY", "ac", "ap"), "f": ("ktin",)}


def recorded(path: Path) -> dict[str, set[str]]:
    words: dict[str, set[str]] = {"m": set(), "f": set()}
    with path.open(newline="") as f:
        for row in csv.reader(f, delimiter="\t"):
            if len(row) > 2 and set(row[2]) <= {"m", "f", "n"}:          # "mn": masculine or neuter
                for gender in words.keys() & set(row[2]):
                    words[gender].add(transliterate(row[1], Scheme.Iast, Scheme.Slp1))
    return words


def _hits(verb: Verb, words: dict[str, set[str]]) -> Iterator[str]:
    for gender, suffixes in SUFFIXES.items():
        for suffix in suffixes:
            yield from (t for t in engine.krdanta.__wrapped__(verb, suffix) if t in words[gender])


def main() -> None:
    words = recorded(Path(sys.argv[1]))
    listed = [root for root, _ in roots._rows()]
    found: set[str] = set()
    deep: set[tuple[roots.Root, tuple[str, ...]]] = set()
    for root in listed:
        for prefixes in ((), *product(PREFIXES), *product(PREFIXES, PREFIXES)):
            hits = set(_hits(Verb(root, prefixes), words))
            found |= hits
            if hits and len(prefixes) == 2:
                deep.add((root, prefixes))
    for root, prefixes in deep:
        for first in PREFIXES:
            found |= set(_hits(Verb(root, (first, *prefixes)), words))
    Path(__file__).with_name("nouns.txt").write_text("\n".join(sorted(found)) + "\n")


if __name__ == "__main__":
    main()

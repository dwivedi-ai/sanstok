"""Reads the transcribed paradigms: "<prefixes-><root>.<class>[+derived] <pada> <tense>[.<voice>] <person> sg du pl | ..."."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from sanstok.contracts import VerbSpec
from sanstok.text import to_slp1

HERE = Path(__file__).parent


@dataclass(frozen=True)
class Box:
    line: int
    spec: VerbSpec
    pada: str
    lakara: str
    voice: str
    person: int
    number: int
    wanted: tuple[str, ...]      # SLP1, the note's first choice first

    def __str__(self) -> str:
        return f"{self.line}:{self.spec.root}.{self.lakara}.{self.pada}.{self.person}{self.number}"


def slp(iast: str) -> str:
    return to_slp1(iast, "iast")


def verb(text: str, *padas: str) -> VerbSpec:
    text, _, derived = text.partition("+")
    *prefixes, root = text.split("-")
    name, gana = root.split(".")
    return VerbSpec(root=name, gana=int(gana), prefixes=prefixes, padas=list(padas), derived=derived)


def boxes(path: Path) -> Iterator[Box]:
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        head, pada, tense, rest = line.split(" ", 3)
        lakara, _, voice = tense.partition(".")
        for group in rest.split("|"):
            person, *cells = group.split()
            for n, cell in enumerate(cells, 1):
                if cell != "-":
                    yield Box(number, verb(head, pada), pada, lakara, voice or "active", int(person), n,
                              tuple(slp(x) for x in cell.split("/")))


def one_nasal(text: str) -> str:
    """saMgacCati and saNgacCati are two spellings of one word."""
    return re.sub(r"[NYRnm](?=[kKgGNcCjJYwWqQRtTdDpPbB])", "M", text)

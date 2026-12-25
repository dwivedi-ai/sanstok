"""Reads the printed paradigms of the research notes, so that the tests come from the sources.

Every cell becomes a `Printed`: which word, which box, and the set of forms the note prints there."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from vidyut.lipi import Scheme, transliterate

NOTES = Path(__file__).resolve().parents[2] / "docs/research_notes/How to write correct Sanskrit"
CASES = {"N": 1, "A": 2, "I": 3, "D": 4, "Ab": 5, "G": 6, "L": 7, "V": 8}
_LINK = re.compile(r"\[([^\]]*)\]\((?:[^()]|\([^)]*\))*\)")


@dataclass(frozen=True)
class Printed:
    table: str
    stem: str
    gender: str
    case: int
    number: int
    forms: frozenset[str]
    spec: dict = field(hash=False, compare=False, default_factory=dict)


def slp(iast: str) -> str:
    return transliterate(iast.strip(), Scheme.Iast, Scheme.Slp1)


def _lines(name: str) -> list[str]:
    return [_LINK.sub(r"\1", line) for line in (NOTES / name).read_text(encoding="utf-8").splitlines()]


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _forms(cell: str) -> frozenset[str]:
    return frozenset(slp(x) for x in cell.split("/")) if cell not in ("—", "", "–") else frozenset()


def _rows(lines: list[str], start: int) -> list[list[str]]:
    """The rows of the first table at or after `start`, without the ruler line."""
    i = start
    while not lines[i].startswith("|"):
        i += 1
    out = []
    while i < len(lines) and lines[i].startswith("|"):
        if not lines[i].startswith("|---"):
            out.append(_cells(lines[i]))
        i += 1
    return out


# The stem as printed -> what the engine is given. Everything else follows from the printed gender.
_SPECS: dict[tuple[str, str], dict] = {
    ("Suci", "n"): {"pos": "adj"}, ("laGu", "n"): {"pos": "adj"}, ("DAtf", "n"): {"pos": "adj"},
    ("jarA", "f"): {}, ("vidvas", "n"): {"pos": "adj"}, ("dadat", "n"): {"pos": "adj"},
    ("pacat", "n"): {"pos": "adj", "klass": "at"}, ("tudat", "n"): {"pos": "adj", "klass": "at_both"},
    ("punarBU", "f"): {},
}


def _spec(stem: str, gender: str, caption: str) -> dict:
    out = {"pos": "n", **_SPECS.get((stem, gender), {})}
    if stem == "Bavat":
        out = {"pos": "adj", "klass": "at"} if "participle" in caption else {"pos": "pron"}
    return out


def full_paradigms() -> list[Printed]:
    """Tables with a caption such as **deva** m. "god" and 8 x 3 cells."""
    lines, out = _lines("03_nominal_inflection.md"), []
    for i, line in enumerate(lines):
        m = re.match(r"\*\*(\S+)\*\* ([mfn])\. “([^”]*)”", line)
        if not m:
            continue
        stem, gender, caption = slp(m[1]), m[2], m[3]
        spec = _spec(stem, gender, caption)
        for row in _rows(lines, i + 1)[1:]:
            for number, cell in enumerate(row[1:4], 1):
                out.append(Printed(f"{m[1]} {gender}. ({caption})", stem, gender, CASES[row[0]], number, _forms(cell), spec))
    return out


_PRINCIPAL = ((1, 1), (2, 1), (3, 1), (1, 3), (2, 3), (3, 2), (3, 3), (7, 3))
_SHORT = ((2, 3), (3, 1), (3, 2), (3, 3), (4, 1), (6, 3), (7, 1), (7, 3))


def principal_forms() -> list[Printed]:
    """2.15 (vAc-type stems) and 3.12 (short stems): one word per row."""
    lines, out = _lines("03_nominal_inflection.md"), []
    for head, places in (("| stem | N sg. | A sg. |", _PRINCIPAL), ("| stem | A pl. | I sg. |", _SHORT)):
        start = next(i for i, line in enumerate(lines) if line.startswith(head))
        for row in _rows(lines, start)[1:]:
            word, gender = row[0].split()
            for (case, number), cell in zip(places, row[1:9], strict=True):
                out.append(Printed(f"{row[0]} (principal forms)", slp(word), gender[0], case, number, _forms(cell), {"pos": "n"}))
    return out


def pronouns() -> list[Printed]:
    lines, out = _lines("03_nominal_inflection.md"), []

    def after(text: str) -> list[list[str]]:
        return _rows(lines, next(i for i, line in enumerate(lines) if line.startswith(text)) + 1)[1:]

    for stem, text in (("tad", "*tad* \"that"), ("etad", "*etad* \"this"), ("yad", "*yad* \"who"), ("kim", "*kim* \"who"),
                       ("idam", "*idam* \"this\":"), ("adas", "*adas* \"that"), ("sarva", "*sarva* \"all\""),
                       ("anya", "*anya* \"other\""), ("pUrva", "*pūrva* \"earlier")):
        for row in after(text):
            for i, cell in enumerate(row[1:10]):
                out.append(Printed(f"{stem} (pronoun)", stem, "mnf"[i // 3], CASES[row[0]], i % 3 + 1, _forms(cell), {"pos": "pron"}))
    for row in after("- No gender and no vocative"):
        for i, cell in enumerate(row[1:7]):
            out.append(Printed("asmad, yuzmad", ("asmad", "yuzmad")[i // 3], "m", CASES[row[0]], i % 3 + 1, _forms(cell), {"pos": "pron"}))
    for row in after("*ubha* \"both\""):
        for i, cell in enumerate(row[1:7]):
            out.append(Printed("ubha, ubhaya", ("uBa", "uBaya")[i // 3], "m", CASES[row[0]], i % 3 + 1, _forms(cell), {"pos": "pron"}))
    for row in after("*prathama* (group E)"):
        for i, cell in enumerate(row[1:10]):
            out.append(Printed("prathama, dvitīya", ("praTama", "dvitIya", "dvitIya")[i // 3], "mmf"[i // 3], CASES[row[0]],
                               i % 3 + 1, _forms(cell), {"pos": "adj"}))
    for row in after("#### 7.5 ena"):
        for case in {"A": (2,), "I": (3,), "G, L": (6, 7)}[row[0]]:
            for (gender, number), cell in zip((("m", 1), ("n", 1), ("f", 1), ("m", 2), ("nf", 2), ("m", 3), ("n", 3), ("f", 3)),
                                              row[1:9], strict=True):
                for g in gender:
                    out.append(Printed("ena", "ena", g, case, number, _forms(cell), {"pos": "pron"}))
    for row in _rows(lines, next(i for i, line in enumerate(lines) if line.startswith("- Any case of *kim*")))[1:]:
        case, number = row[0].split()
        for gender, cell in zip("mnf", row[1:4], strict=True):
            out.append(Printed("kaścit", "kiMcit", gender, CASES[case], 1 if number == "sg." else 3, _forms(cell), {"pos": "pron"}))
    return out


_PAREN = re.compile(r"\(\*([^*]+)\*\)")


def numerals() -> list[Printed]:
    """Note 08, A2. "same" repeats the masculine; 5 stands for pañcan and so on."""
    lines, out = _lines("08_numerals_dates_metre.md"), []

    def table(head: str) -> list[list[str]]:
        return _rows(lines, next(i for i, line in enumerate(lines) if line.startswith(head)))

    def forms(cell: str) -> frozenset[str]:
        return frozenset(slp(x) for x in _PAREN.findall(cell))

    def add(stem: str, genders: str, cases: str, number: int, cell_forms: frozenset[str], **spec: str) -> None:
        for name in cases.split("/"):
            for g in genders:
                out.append(Printed(f"{stem} (numeral)", stem, g, CASES[name], number, cell_forms, {"pos": "num", **spec}))

    for row in table("| Case | m. | n. | f. |")[1:]:
        for g, cell in zip("mnf", row[1:4], strict=True):
            add("eka", g, row[0], 1, forms(cell))
    for row in table("| Case | 2 m. |")[1:]:
        last = frozenset()
        for (stem, g, number), cell in zip((("dvi", "m", 2), ("dvi", "fn", 2), ("tri", "m", 3), ("tri", "n", 3), ("tri", "f", 3),
                                            ("catur", "m", 3), ("catur", "n", 3), ("catur", "f", 3)), row[1:9], strict=True):
            last = last if cell == "same" else forms(cell)
            add(stem, g, row[0], number, last)
    for row in table("| Case | 5 | 6 | 8 |")[1:]:
        for stem, cell in zip(("paYcan", "zaz", "azwan"), row[1:4], strict=True):
            add(stem, "m", row[0], 3, forms(cell))
    for row in table("| Case (sg.) |")[1:]:
        for (stem, g), cell in zip((("viMSati", "f"), ("triMSat", "f"), ("Sata", "n")), row[1:4], strict=True):
            add(stem, g, row[0], 1, forms(cell))
    return out


def cardinals() -> list[tuple[int, list[str], list[str]]]:
    """Table 1 of note 08: number, cardinal stems, ordinal stems."""
    rows = _rows(_lines("08_numerals_dates_metre.md"), 20)
    star = re.compile(r"\*([^*]+)\*")
    return [(int(r[0]), [slp(x) for x in star.findall(r[2])], [slp(x) for x in star.findall(r[3])]) for r in rows[1:]]


def comparison() -> list[tuple[str, list[str], list[str]]]:
    """Note 03, section 8: positive, comparatives, superlatives."""
    lines = _lines("03_nominal_inflection.md")
    start = next(i for i, line in enumerate(lines) if line.startswith("| positive | meaning |"))
    return [(slp(r[0]), [slp(x) for x in r[2].split(",")], [slp(x) for x in r[3].split(",")]) for r in _rows(lines, start)[1:]]


def everything() -> list[Printed]:
    return full_paradigms() + principal_forms() + pronouns() + numerals()

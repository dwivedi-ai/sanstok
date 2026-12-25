"""The 9,007 declension tables of ashtadhyayi.com, and how to ask our engine for the same word.

The file is a download (see its BUILD.json); it is read as plain data. Being the site's own output, it
is a second opinion, not a judge: `shabda_differences.tsv` holds a verdict for every table that differs."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache

from vidyut.lipi import Scheme, transliterate

from sanstok.contracts import NominalSpec
from sanstok.forms.nominal import decline_cell, pronouns
from sanstok.paths import data_dir

FILE = data_dir() / "sources/ashtadhyayi-shabda/data2.txt"
GENDER = {"P": "m", "S": "f", "N": "n", "A": "m"}
VOICED = {"d": "t", "g": "k", "q": "w", "b": "p"}

# The table lists a feminine or a participle under a stem that does not say so.
SPECIAL = {
    ("gopA", "f"): {"klass": "A_root"}, ("pacat", "n"): {"klass": "at"}, ("dIvyat", "n"): {"klass": "at"},
    ("sAnu", "n"): {"genders": ["m", "n"]}, ("krozwu", "f"): {"stem": "krozwrI"},
}
FEMININE_OF = {"nemA": "nema"} | {stem[:-1] + "A": stem for stem in pronouns.CLASSES}


@dataclass(frozen=True)
class ShabdaTable:
    stem: str
    gender: str
    cells: tuple[frozenset[str], ...]                         # case by case, three numbers each


def _slp(text: str) -> str:
    return transliterate(text.strip(), Scheme.Devanagari, Scheme.Slp1)


def _cell(text: str) -> frozenset[str]:
    """Forms before a pause are printed twice, as -d and -t; we give the second."""
    forms = {_slp(form.replace("हे ", "")) for form in text.split("-") if form.strip()}
    return frozenset(f for f in forms if f[:-1] + VOICED.get(f[-1], "?") not in forms)


@lru_cache(maxsize=1)
def tables() -> list[ShabdaTable]:
    entries = json.loads(FILE.read_text(encoding="utf-8"))["data"]
    return [ShabdaTable(_slp(e["word"]), GENDER[e["linga"]], tuple(_cell(c) for c in e["forms"].split(";"))) for e in entries]


def specs(table: ShabdaTable) -> list[NominalSpec]:
    """The word as adjective, noun, pronoun or numeral: the site does not say which it means."""
    stem, gender = table.stem, table.gender
    special = SPECIAL.get((stem, gender), {})
    out = [NominalSpec(**{"stem": stem, "pos": pos, "genders": [gender], **({"feminine": stem} if gender == "f" and pos == "adj" else {}),
                          **special}) for pos in ("n", "adj", "pron", "num")]
    if gender == "f" and stem in FEMININE_OF:
        out.append(NominalSpec(stem=FEMININE_OF[stem], pos="pron", genders=["f"]))
    return out


def missing(table: ShabdaTable, spec: NominalSpec) -> int:
    """How many of the 24 boxes lack a form that the site prints."""
    count = 0
    for i, forms in enumerate(table.cells):
        ours = {f.text.slp1 for f in decline_cell(spec, table.gender, i // 3 + 1, i % 3 + 1)}
        count += not forms <= ours
    return count


def best(table: ShabdaTable) -> int:
    fewest = 24
    for spec in specs(table):
        try:
            fewest = min(fewest, missing(table, spec))
        except ValueError:                                    # no table for such a stem: counts as all missing
            continue
        if not fewest:
            break
    return fewest

"""Raw access to content/rules for the validator, apart from the code under test."""

from __future__ import annotations

import csv
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "content" / "rules"
SUTRA_ID = re.compile(r"[1-8]\.[1-4]\.\d{1,3}")
NAME_ID = re.compile(r"[a-z]+\.[a-z0-9]+(?:-[a-z0-9]+)*")
VERB_ID = re.compile(r"(?:[A-Za-z]+-)*(?P<root>[A-Za-z]+)\.v(?P<gana>\d+)")
WORD_ID = re.compile(r"[A-Za-z]+\.(?:ind|adj|n|m|f|pron|num)")

_Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


@lru_cache(maxsize=None)
def load(name: str) -> Any:
    return yaml.load((RULES / name).read_text(encoding="utf-8"), _Loader)


def items(pattern: str) -> list[tuple[str, dict[str, Any]]]:
    return [(path.name, item) for path in sorted(RULES.glob(pattern)) for item in load(path.name)]


CARDS = items("cards_*.yaml")
FRAMES = items("frames_*.yaml")
FRIENDS = items("false_friends.yaml")


@lru_cache(maxsize=1)
def sources() -> dict[str, dict[str, str]]:
    path = ROOT / "content" / "sources" / "library_grammar.yaml"
    return yaml.load(path.read_text(encoding="utf-8"), _Loader)


@lru_cache(maxsize=1)
def sutras() -> dict[str, str]:
    path = ROOT / "data" / "vidyut" / "prakriya" / "sutrapatha.tsv"
    lines = path.read_text(encoding="utf-8").splitlines()
    return dict(line.split("\t")[:2] for line in lines if "\t" in line)


@lru_cache(maxsize=1)
def roots() -> set[tuple[str, str]]:
    """(root, class) of the Dhatupatha as the form engine spells them."""
    path = ROOT / "src" / "sanstok" / "forms" / "roots.tsv"
    with path.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    return {(name, row["gana"]) for row in rows for name in [row["name"], *row["alias"].split()] if name}

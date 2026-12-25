"""Names of people and places from content/names. Knowing them keeps a friend called Neha from being read as na + IhA."""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache

import yaml

from ..paths import content_dir
from ..text import to_slp1

_GENDERS = {"given_f": "f", "given_m": "m", "surname": "m", "place_n": "n", "place_m": "m", "place_f": "f"}


@lru_cache(maxsize=1)
def _listed() -> dict[str, set[str]]:
    """Stem -> its genders."""
    found: dict[str, set[str]] = defaultdict(set)
    for path in sorted((content_dir() / "names").glob("*.yaml")):
        for kind, rows in yaml.safe_load(path.read_text(encoding="utf-8")).items():
            for name in " ".join(rows).split():
                found[to_slp1(name)].add(_GENDERS[kind])
    for stem in [s for s, genders in found.items() if "m" in genders]:           # guptA by 4.1.4, dvivedinI by 4.1.5
        if feminine := {"a": stem[:-1] + "A", "n": stem + "I"}.get(stem[-1] if stem.endswith(("a", "in")) else ""):
            found[feminine].add("f")
    return dict(found)


def genders(stem: str) -> set[str]:
    return _listed().get(stem, set())


def unchanging(word: str) -> str:
    """The gender of a name that Sanskrit cannot decline, written as it is: pUnama or pUnam, puRe. Otherwise empty."""
    for stem in (word, word + "a"):
        if (stem[-1] in "eEoO" or stem[-1] == "a" and "f" in genders(stem)) and (found := genders(stem)):
            return "f" if stem[-1] == "a" else min(found)
    return ""


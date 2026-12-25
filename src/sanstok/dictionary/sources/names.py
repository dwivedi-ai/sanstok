"""Names of people and places from content/names, our own list. Those that no other source has become entries of their own."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import yaml

from ...text import to_slp1
from ..records import RawSense, Row

ID = "indian_names"
_KINDS = {                                          # gender, Hindi, English
    "given_f": ("f", "स्त्री का नाम", "a woman's name"), "given_m": ("m", "पुरुष का नाम", "a man's name"),
    "surname": ("m", "कुलनाम", "a surname"), "place_n": ("n", "एक जगह का नाम", "name of a place"),
    "place_m": ("m", "एक जगह का नाम", "name of a place"), "place_f": ("f", "एक जगह का नाम", "name of a place"),
}
_PLAIN = str.maketrans({"A": "a", "I": "i", "U": "u", "f": "ri", "E": "ai", "O": "au", "K": "kh", "G": "gh", "c": "ch", "C": "chh", "J": "jh", "W": "th",
                        "Q": "dh", "T": "th", "D": "dh", "P": "ph", "B": "bh", "w": "t", "q": "d", "N": "n", "Y": "n", "R": "n", "S": "sh", "z": "sh",
                        "M": "n", "H": "h"})


def in_print(stem: str) -> str:
    """As newspapers write it: Mira, Sharma, Dvivedi."""
    return stem.removesuffix("n").translate(_PLAIN).capitalize() if stem.endswith(("an", "in")) else stem.translate(_PLAIN).capitalize()


def rows(folder: Path) -> Iterator[Row]:
    for path in sorted(folder.glob("*.yaml")):
        for kind, listed in yaml.safe_load(path.read_text(encoding="utf-8")).items():
            gender, hi, en = _KINDS[kind]
            for name in " ".join(listed).split():
                stem = to_slp1(name)
                shown = f"{name[:-3]}ी" if stem.endswith("in") else f"{name[:-2]}ा" if stem.endswith("an") else name        # द्विवेदी, शर्मा
                yield Row(ID, kind, stem, "name", [RawSense(f"{in_print(stem)}, {en}", f"{shown}, {hi}", "modern", src=ID, hi_by="sanstok", where=kind)],
                          genders=() if stem[-1] in "eEoO" or stem[-1] == "a" and gender == "f" else (gender,))        # pUnama, puRe: no declension

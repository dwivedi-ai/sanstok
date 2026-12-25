"""Roots with Sanskrit, Hindi and English meanings, and what each prefix makes of them (ashtadhyayi.com)."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path

from vidyut.lipi import Scheme, transliterate

from ..prefixes import canonical, split_group
from ..records import RawSense, Row, VerbKey
from . import left_out

ID = "ashtadhyayi"


def _slp1(deva: str) -> str:
    return transliterate(deva.strip(), Scheme.Devanagari, Scheme.Slp1)


def _hindi(text: str, index: str, sanskrit: str = "") -> str:
    """The Hindi gloss. Where nobody wrote one the file repeats the Sanskrit; that is no Hindi."""
    if text.strip() == sanskrit.strip() or re.search(r"्(?:$|[ ,])|(?:ायाम्|योः|ेषु|नौ|धौ|तौ|णे|नयोः)$", text.strip()):
        return ""
    pieces = re.split(r"\s*,\s*", re.sub(r"\s+", " ", text).strip(" ,;।-"))
    return ", ".join(left_out.hindi(pieces, ID, index)).strip(" ,;।-")


def rows(path: Path) -> Iterator[Row]:
    for d in json.loads(path.read_text(encoding="utf-8"))["data"]:
        root, gana = _slp1(d["dhatu"]), int(d["gana"])
        if gana == 10 and len(root) > 3 and root.endswith("a"):     # raca, kaTa: the a keeps the vowel short (racayati) and is no part of the root
            root = root[:-1]
        if not re.fullmatch(r"[A-Za-z]+", root) or not 1 <= gana <= 10:
            continue
        en, hi = d.get("artha_english", "").strip(" ,;"), _hindi(d.get("artha_hindi", ""), d["baseindex"], d.get("artha", ""))
        padas = {"P": ("P",), "A": ("A",), "U": ("P", "A")}.get(d.get("pada", ""), ())
        level = 1 if "common" in d.get("tags", "") else 0
        row = Row(ID, d["baseindex"], root, "v", verb=VerbKey(root, gana), padas=padas, count=level)
        if en or hi:
            row.senses = [RawSense(en, hi, src=ID, hi_by="source" if hi else "", where=d["baseindex"])]
        yield row
        for p in d.get("upasargas", []):
            names = tuple(q for x in p["name"].split("+") for q in split_group(canonical(_slp1(x))) or (canonical(_slp1(x)),))
            meaning = _hindi(p.get("artha_hindi", ""), d["baseindex"])
            if meaning and all(re.fullmatch(r"[A-Za-z]+", x) for x in names):
                yield Row(ID, f"{d['baseindex']} {p['name']}", "", "v", [RawSense("", meaning, src=ID, hi_by="source", where=d["baseindex"])],
                          verb=VerbKey(root, gana, names), count=level)

"""Rebuild `roots.tsv`, the list of verb roots: `uv run python -m sanstok.forms.build_roots <ashtadhyayi data.txt>`.

Joins two lists that share their numbering: Vidyut's Dhatupatha (accented spellings, which decide the
grammar) and the root list of ashtadhyayi.com (meanings in Hindi and English, transitivity, common roots).
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

from vidyut.prakriya import Data, Vyakarana

from ..paths import need
from .roots import COLUMNS, TABLE



def _tidy(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r",(?=\S)", ", ", text)).strip(" ,")


def _homorganic(name: str) -> str:
    """n before a consonant becomes the nasal of its class: ancu -> aYc, punsa -> puMs."""
    for nasal, after in (("N", "kKgG"), ("Y", "cCjJ"), ("R", "wWqQ"), ("n", "tTdD"), ("m", "pPbB"), ("M", "Szsh")):
        name = re.sub(f"[nmNYRM](?=[{after}])", nasal, name)
    return name


def _bare(upadesha: str) -> str:
    """The spelling without its markers and with the sounds of 6.1.64-65 replaced."""
    s = re.sub(r"[\\\\^]", "", upadesha)
    nasal = bool(re.search(r"i~[NY]?$", s))                    # citi~ has a nasal: cint, 7.1.58
    s = re.sub(r"^(o~|u~|qu(?=.)|Yi|wu)", "", s)
    if "~" not in s and len(s) > 2 and s.endswith("a"):        # kaTa and others of class 10, taught with a real -a
        s = s[:-1]
    else:
        s = re.sub(r"(i~r|[aAiIuUfFxeo]~z?|[NYRkzwpH])$", "", s) or s
    if s[0] == "z" and s[1:2] not in ("W", "k") or s[:2] == "zW" and s != "zWiv":
        s = "s" + {"w": "t", "W": "T", "R": "n"}.get(s[1:2], s[1:2]) + s[2:]
    elif s[0] == "R":
        s = "n" + s[1:]
    if nasal:
        s = re.sub(r"([^aAiIuUfFeEoO]+)$", r"n\1", s)
    return _homorganic(s)


def _names(upadesha: str, gana: int, stem: str) -> list[str]:
    """The everyday name first, then the other spelling if there is one.

    Vidyut's stem is the everyday name unless it already holds a suffix or prefix (cori, gopAya, jugupsa, ASAs)."""
    bare = _bare(upadesha)
    extended = gana == 10 or len(stem) > len(bare) + 1 or stem.endswith("i") and not bare.endswith("i") or stem == "ASAs"
    return [bare] if extended else list(dict.fromkeys((stem, bare)))


def main(source: Path) -> None:
    extra = {d["baseindex"]: d for d in json.loads(source.read_text())["data"]}
    vyakarana = Vyakarana(log_steps=False)
    rows = []
    for e in Data(str(need("vidyut/prakriya"))).load_dhatu_entries():
        gana = int(e.code[:2])
        stems = [p.text for p in vyakarana.derive(e.dhatu)]
        if not 1 <= gana <= 10 or not stems:
            continue
        x = extra[e.code]
        name, *alias = _names(e.dhatu.aupadeshika, gana, min(stems, key=len))
        rows.append({
            "code": e.code, "upadesha": e.dhatu.aupadeshika, "gana": gana,
            "group": str(e.dhatu.antargana or ""), "name": name, "alias": " ".join(alias),
            "object": x["karma"], "common": int("common" in x["tags"].split(",")), "standard": int(bool(x["sk"])),
            "artha": e.artha, "hi": _tidy(x["artha_hindi"]), "en": _tidy(x["artha_english"])})
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

"""Reading content/glosses for the tests."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "content" / "glosses"
SOURCES = ROOT / "content" / "sources" / "glosses.yaml"
DATA = ROOT / "data"

_CLASS_NASAL = {c: n for n, row in {"N": "kKgGN", "Y": "cCjJY", "R": "wWqQR", "n": "tTdDn", "m": "pPbBm"}.items() for c in row}


def read(path: Path) -> Any:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))


@lru_cache(None)
def files() -> dict[str, Any]:
    return {p.name: read(p) for p in sorted(FOLDER.glob("*.yaml"))}


@lru_cache(None)
def entries() -> list[dict[str, Any]]:
    return [e for f in files().values() for e in f["entries"]]


def senses() -> list[tuple[dict[str, Any], dict[str, Any]]]:
    return [(e, s) for e in entries() for s in e["senses"]]


def fold(slp1: str) -> str:
    """One spelling for anusvara or class nasal, and for a consonant doubled after r."""
    s = re.sub(r"M(?=([kKgGNcCjJYwWqQRtTdDnpPbBm]))", lambda m: _CLASS_NASAL[m[1]], slp1)
    s = re.sub(r"(?<=r)([kgcjwqtdpbmyvln])\1", r"\1", s)
    return re.sub(r"(?<=r)(gG|jJ|qQ|dD|bB|cC|tT)", lambda m: m[1][1], s)


@lru_cache(None)
def vaidya() -> dict[str, set[str]]:
    """Headword -> pages."""
    out: dict[str, set[str]] = {}
    text = (DATA / "sources/vaidya/lrv.txt").read_text(encoding="utf-8")
    for page, word in re.findall(r"<L>[\d.]+<pc>(\d+)-\d+<k1>([^<]*)", text):
        out.setdefault(fold(word), set()).add(page.lstrip("0"))
    return out


@lru_cache(None)
def dcs_ids() -> set[str]:
    with (DATA / "sources/dcs-lookup/dictionary.csv").open(encoding="utf-8", errors="replace") as f:
        return {line.split("\t", 1)[0] for line in f}

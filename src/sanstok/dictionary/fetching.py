"""Downloads the open sources of the dictionary into data/sources, each with a BUILD.json that says what it is and where it comes from.

The files are data and nothing in them is ever run. Wiktionary is read as a stream of 3 GB, of which only the
Sanskrit and Hindi parts are kept.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import urllib.request
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from .. import paths

Progress = Callable[[str], None]
_RAW = "https://raw.githubusercontent.com/"
_DCS = _RAW + "OliverHellwig/sanskrit/master/dcs/data/conllu/"
_VAIDYA = _RAW + "sanskrit-lexicon/csl-orig/main/v02/lrv/"
_DHATU = _RAW + "ashtadhyayi-com/data/master/"
WIKTIONARY = "https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz"
_AGENT = {"User-Agent": "dictionary-setup/1.0"}


@dataclass(frozen=True)
class Item:
    folder: str
    licence: str
    credit: str
    files: dict[str, str]                           # name -> link


ITEMS = (
    Item("dcs-lookup", "CC BY 4.0", "Oliver Hellwig: Digital Corpus of Sanskrit (DCS), 2010-2024",
         {name: _DCS + "lookup/" + name for name in ("dictionary.csv", "word-senses.csv", "sembank-relations.csv", "sembank-attestations.xml")}
         | {"README.md": _DCS + "readme.md"}),
    Item("vaidya", "GNU GPL 3.0", "L. R. Vaidya: The Standard Sanskrit-English Dictionary (1889), digitised by the Cologne Digital Sanskrit Lexicon",
         {name: _VAIDYA + name for name in ("lrv.txt", "lrvheader.xml")}),
    Item("ashtadhyayi", "free to use with credit to ashtadhyayi.com", "ashtadhyayi.com, dhatu data",
         {name: _DHATU + "dhatu/" + name for name in ("data.txt", "dhatuprayogas.txt", "dhatuforms_krut.txt")} | {"README.md": _DHATU + "README.md"}),
)
_WIKTIONARY_ITEM = Item("wiktionary", "CC BY-SA 4.0", "English Wiktionary contributors; extracted by wiktextract (kaikki.org)",
                        {f"{name}.jsonl.gz": WIKTIONARY for name in ("sanskrit", "hindi", "english-translations")})


def _open(link: str) -> Any:
    return urllib.request.urlopen(urllib.request.Request(link, headers=_AGENT), timeout=60)


def _record(item: Item, folder: Path) -> None:
    out: dict[str, Any] = {"date": date.today().isoformat(), "licence": item.licence, "credit": item.credit, "files": {}}
    for name, link in item.files.items():
        raw = (folder / name).read_bytes()
        lines = (gzip.decompress(raw) if name.endswith(".gz") else raw).count(b"\n")
        out["files"][name] = {"link": link, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "lines": lines}
    (folder / "BUILD.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def fetch(progress: Progress | None = None, *, wiktionary: bool = True, again: bool = False) -> None:
    """Get what is missing; `again` gets everything anew. A half-finished file never takes the place of a good one."""
    say: Progress = progress or (lambda _: None)
    root = paths.data_dir() / "sources"
    for item in ITEMS:
        folder = root / item.folder
        folder.mkdir(parents=True, exist_ok=True)
        if not again and (folder / "BUILD.json").exists():
            continue
        for name, link in item.files.items():
            say(f"downloading {item.folder}/{name}")
            part = folder / f"{name}.part"
            with _open(link) as source, part.open("wb") as target:
                while chunk := source.read(1 << 20):
                    target.write(chunk)
            os.replace(part, folder / name)
        _record(item, folder)
    folder = root / _WIKTIONARY_ITEM.folder
    if wiktionary and (again or not (folder / "BUILD.json").exists()):
        say("reading Wiktionary (3 GB, only the Sanskrit and Hindi parts are kept)")
        folder.mkdir(parents=True, exist_ok=True)
        with _open(WIKTIONARY) as source:
            keep_wiktionary(gzip.GzipFile(fileobj=source), folder)
        _record(_WIKTIONARY_ITEM, folder)


# ---------------------------------------------------------------- Wiktionary

_UNUSED = ("translations", "descendants", "head_templates", "inflection_templates", "categories", "hyphenations")
_TRANSLATION = ("lang_code", "word", "roman", "sense", "tags", "alt", "note")


def _translations(found: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{k: t[k] for k in _TRANSLATION if k in t} for t in found if t.get("lang_code") in ("sa", "hi") and t.get("word")]


def _kept(line: bytes) -> tuple[str, bytes] | None:
    """(file, line to write) for a line of the dump that concerns Sanskrit or Hindi."""
    if b'"lang_code": "sa"' not in line and b'"lang_code": "hi"' not in line:
        return None
    word = json.loads(line)
    code = word.get("lang_code")
    if code == "sa":
        return "sanskrit", line
    if code == "hi":
        for key in _UNUSED:
            word.pop(key, None)
        return "hindi", json.dumps(word, ensure_ascii=False).encode() + b"\n"
    if code != "en":
        return None
    listed = _translations(word.get("translations", []))
    senses = [{"glosses": s.get("glosses", []), "tags": s.get("tags", []), "topics": s.get("topics", []),
               "translations": _translations(s.get("translations", []))} for s in word.get("senses", [])]
    if not listed and not any(s["translations"] for s in senses):
        return None
    small = {"word": word["word"], "pos": word.get("pos"), "senses": senses, "translations": listed}
    return "english-translations", json.dumps(small, ensure_ascii=False).encode() + b"\n"


def keep_wiktionary(lines: Iterable[bytes], folder: Path) -> Counter[str]:
    """Split the dump into the three files that the dictionary reads."""
    names = [name.removesuffix(".jsonl.gz") for name in _WIKTIONARY_ITEM.files]
    out = {name: gzip.open(folder / f"{name}.jsonl.gz.part", "wb", compresslevel=6) for name in names}
    count: Counter[str] = Counter()
    try:
        for line in lines:
            if kept := _kept(line):
                out[kept[0]].write(kept[1])
                count[kept[0]] += 1
    finally:
        for f in out.values():
            f.close()
    for name in names:
        os.replace(folder / f"{name}.jsonl.gz.part", folder / f"{name}.jsonl.gz")
    return count

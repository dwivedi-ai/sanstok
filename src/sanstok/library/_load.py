"""Reading the YAML of content/rules and turning its short notation into contract objects."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml
from vidyut.lipi import Scheme, transliterate

from ..contracts import Bi, Example, Sa, Source
from ..paths import content_dir

_Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def read(pattern: str) -> list[dict[str, Any]]:
    """All items of the files that match, in file order. Each item keeps the file name for messages."""
    items: list[dict[str, Any]] = []
    for path in sorted((content_dir() / "rules").glob(pattern)):
        for item in yaml.load(path.read_text(encoding="utf-8"), _Loader) or []:
            item["_file"] = path.name
            items.append(item)
    return items


def read_map(name: str) -> dict[str, Any]:
    path = content_dir() / "rules" / name
    return yaml.load(path.read_text(encoding="utf-8"), _Loader) or {}


@lru_cache(maxsize=None)
def slp1(deva: str) -> str:
    return transliterate(deva, Scheme.Devanagari, Scheme.Slp1)


@lru_cache(maxsize=None)
def sa_from_deva(deva: str) -> Sa:
    code = slp1(deva)
    return Sa(slp1=code, deva=deva, iast=transliterate(code, Scheme.Slp1, Scheme.Iast))


def bi(value: dict[str, str] | None) -> Bi | None:
    return None if value is None else Bi(hi=value["hi"], en=value["en"])


def source(ref: str) -> Source:
    """"kashika 1.4.33" -> Source(id="kashika", where="1.4.33")."""
    key, _, where = ref.partition(" ")
    return Source(id=key, where=where)


def example(value: dict[str, Any]) -> Example:
    ref = value.get("source")
    return Example(
        text=sa_from_deva(value["sa"]),
        meaning=Bi(hi=value["hi"], en=value["en"]),
        source=source(ref) if ref else None,
        composed=bool(value.get("composed", False)),
    )

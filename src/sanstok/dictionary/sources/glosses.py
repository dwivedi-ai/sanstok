"""Our own core vocabulary, content/glosses/*.yaml. Its senses win over every other source."""

from __future__ import annotations

import logging
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

from ..prefixes import canonical
from ..records import RawSense, Row, VerbKey

ID = "glosses"
log = logging.getLogger(__name__)


class _Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """Plain YAML reads the words no, on, yes and off as truth values; here only true and false are."""


_Loader.yaml_implicit_resolvers = {first: [(tag, pattern) for tag, pattern in found if tag != "tag:yaml.org,2002:bool"]
                                   for first, found in _Loader.yaml_implicit_resolvers.items()}
_Loader.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$"), list("tf"))


def _load(path: Path) -> dict[str, Any]:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader) or {}


def _sense(s: dict[str, Any]) -> RawSense:
    examples = tuple({"sa": e["sa"], "hi": e.get("hi", ""), "en": e.get("en", ""), "composed": bool(e.get("composed")),
                      "source": e.get("source")} for e in s.get("examples", []) if e.get("sa"))
    source = s.get("source") or {}
    return RawSense(str(s.get("en", "")), str(s.get("hi", "")), s.get("usage", ""), where=str(source.get("where", "")),
                    src=str(source.get("id", ID)), hi_by=s.get("hi_by", "sanstok"), examples=examples,
                    note=s.get("note"), case_note=s.get("cases"), id=str(s.get("id", "")), reviewed=bool(s.get("reviewed", False)))


def _row(e: dict[str, Any]) -> Row:
    row = Row(ID, e["id"], e["lemma"], e["pos"], [_sense(s) for s in e.get("senses", [])], id=e["id"], level=e.get("level"),
              false_friend=e.get("false_friend"))
    row.related = tuple(e.get("related") or ())
    row.near = tuple(n for n in e.get("near") or () if n.get("id"))
    row.synonyms = tuple(n["id"] for n in row.near)
    row.topics = tuple(e.get("topics") or ())
    if e["pos"] == "v" and (v := e.get("verb")):
        prefixes = tuple(canonical(p) for p in v.get("prefixes") or ())
        row.verb = VerbKey(v["root"], int(v["gana"]), prefixes, v.get("derived") or "")
        row.upadesha, row.padas = v.get("upadesha", ""), tuple(v.get("padas") or ())
        row.parts = tuple(v.get("prefixes") or ())                  # as written, for the form engine
        row.klass = e.get("present", "")
    elif n := e.get("nominal"):
        row.genders, row.feminine = tuple(n.get("genders") or ()), n.get("feminine") or ""
        row.only_number, row.klass = n.get("only_number"), n.get("klass") or ""
        row.root = n.get("stem") or ""
    return row


def rows(folder: Path) -> Iterator[Row]:
    """A file or an entry that is not finished yet is skipped with a warning, so that one slip does not stop the build."""
    seen: set[str] = set()
    for path in sorted(folder.glob("*.yaml")):
        try:
            entries = _load(path).get("entries") or []
        except yaml.YAMLError as error:
            log.warning("%s cannot be read: %s", path.name, error)
            continue
        for e in entries:
            try:
                row = _row(e)
            except (KeyError, TypeError, ValueError) as error:
                log.warning("%s: entry %r skipped: %r", path.name, e.get("id") if isinstance(e, dict) else e, error)
                continue
            if row.id in seen:
                log.warning("%s: id %s occurs twice", path.name, row.id)
                continue
            seen.add(row.id)
            yield row

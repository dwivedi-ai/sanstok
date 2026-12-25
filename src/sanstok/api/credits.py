"""Everyone whose work sanstok stands on, read from content/sources/*.yaml, so that no credit can be forgotten."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from ..paths import content_dir
from .shapes import SourceCard

BEGIN, END = "<!-- credits: written by `sanstok credits --write`, do not edit -->", "<!-- end of credits -->"


def sources() -> list[SourceCard]:
    files = tuple((p, p.stat().st_mtime_ns) for p in sorted((content_dir() / "sources").glob("*.yaml")))
    return list(_read(files))


@lru_cache(maxsize=2)
def _read(files: tuple[tuple[Path, int], ...]) -> tuple[SourceCard, ...]:
    found = []
    for path, _ in files:
        for key, about in (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).items():
            url = str(about.get("url") or "")
            found.append(SourceCard(id=str(key), module=path.stem, label=str(about.get("label") or ""), licence=str(about.get("licence") or ""),
                                    url=url if url.startswith("http") else ""))       # our own notes name a file instead
    return tuple(found)


def _same_work(card: SourceCard) -> str:
    """The same address is the same work, however two modules describe it."""
    return card.url.rstrip("/") or card.label


def as_markdown() -> str:
    """One line for each work; a work that several modules use stands once, with every licence note about it."""
    works: dict[str, list[SourceCard]] = {}
    for card in sources():
        works.setdefault(_same_work(card), []).append(card)
    lines = ["| Work | Licence or terms |", "|---|---|"]
    for cards in sorted(works.values(), key=lambda c: c[0].label.lower()):
        first = max(cards, key=lambda c: len(c.label))
        label = _cell(first.label)
        name = f"[{label}]({first.url})" if first.url else label
        lines.append(f"| {name} | {'; '.join(dict.fromkeys(_cell(c.licence) for c in cards if c.licence))} |")
    return "\n".join(lines)


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def write_into(readme: Path) -> bool:
    """Put the credits between their two marks. True when that changed the file."""
    old = readme.read_text(encoding="utf-8")
    block = f"{BEGIN}\n{as_markdown()}\n{END}"
    new, count = re.subn(re.escape(BEGIN) + ".*?" + re.escape(END), lambda _: block, old, count=1, flags=re.DOTALL)
    if not count:
        raise ValueError(f"{readme.name} has no place for the credits: it needs the lines {BEGIN!r} and {END!r}")
    if new != old:
        readme.write_text(new, encoding="utf-8")
    return new != old

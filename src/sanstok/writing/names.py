"""Folder names for pieces: readable, plain ASCII, and never able to point outside the folder."""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from pathlib import Path

from .errors import BadId
from .latin import to_latin

_FORBIDDEN = re.compile(r'[/\\:*?"<>|\x00-\x1f\x7f]')


def slug(title: str) -> str:
    latin = unicodedata.normalize("NFD", to_latin(title[:200])).encode("ascii", "ignore").decode().lower()
    words = re.findall(r"[a-z0-9]+", latin.replace("'", ""))
    out = ""
    for word in words:
        if out and len(out) + len(word) > 40:
            break
        out = f"{out}-{word}" if out else word[:40]
    return out


def new_id(title: str, kind: str, day: date, taken: set[str]) -> str:
    base = f"{day.isoformat()}-{slug(title) or kind}"
    name, n = base, 1
    while name in taken:
        n += 1
        name = f"{base}-{n}"
    return name


def folder_of(root: Path, piece_id: str) -> Path:
    """The folder for an id. A person may rename folders, so any harmless name is accepted."""
    if (not piece_id or len(piece_id) > 200 or piece_id.startswith(".") or piece_id != piece_id.strip()
            or _FORBIDDEN.search(piece_id)):
        raise BadId
    folder = root / piece_id
    try:
        inside = folder.resolve().parent == root.resolve()
    except (OSError, ValueError):
        inside = False
    if not inside:
        raise BadId
    return folder

"""Where things live. Nothing else in the program builds these paths by hand."""

from __future__ import annotations

import os
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]


class MissingData(RuntimeError):
    """Built data is absent. The API turns this into a clear message."""


def content_dir() -> Path:
    """Hand-written, versioned content: lessons, rules, glosses, idioms."""
    return Path(os.environ.get("SANSTOK_CONTENT", _REPO / "content"))


def data_dir() -> Path:
    """Downloaded and built data. Can always be recreated with `sanstok setup`."""
    return Path(os.environ.get("SANSTOK_DATA", _REPO / "data"))


def user_dir() -> Path:
    """The person's own writing and progress. Private: never committed, never sent anywhere."""
    return Path(os.environ.get("SANSTOK_USER", Path.home() / "Sanstok"))


def need(rel: str) -> Path:
    p = data_dir() / rel
    if not p.exists():
        raise MissingData(f"{p} is missing. Run: uv run sanstok setup")
    return p

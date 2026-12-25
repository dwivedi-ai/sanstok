"""Read-only access to data/corpus.db: one connection per thread, reopened when the file is rebuilt."""

from __future__ import annotations

import sqlite3
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..contracts import Features
from ..paths import need

_local = threading.local()
_cache: dict[str, tuple[tuple[str, int], Any]] = {}


def _stamp() -> tuple[str, int]:
    path = need("corpus.db")
    return str(path), path.stat().st_mtime_ns


def connection() -> sqlite3.Connection:
    stamp = _stamp()
    if getattr(_local, "stamp", None) != stamp:
        _local.db = _open(Path(stamp[0]))
        _local.stamp = stamp
    return _local.db


def _open(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(f"{path.absolute().as_uri()}?mode=ro&immutable=1", uri=True)
    db.executescript("PRAGMA query_only=1; PRAGMA mmap_size=536870912; PRAGMA cache_size=-4000;")
    return db


def tags() -> dict[int, tuple[bool, Features]]:
    """Feature id to (member of a compound, features). A few thousand rows, shared by all threads, never changed."""
    return cached("tags", _load_tags)


def _load_tags() -> dict[int, tuple[bool, Features]]:
    rows = connection().execute("SELECT id, member, features FROM feats").fetchall()
    return {n: (bool(member), Features.model_validate_json(text)) for n, member, text in rows}


def cached(name: str, load: Callable[[], Any]) -> Any:
    """Keeps a small table in memory until the database file changes."""
    stamp = _stamp()
    found = _cache.get(name)
    if found is None or found[0] != stamp:
        found = _cache[name] = stamp, load()
    return found[1]

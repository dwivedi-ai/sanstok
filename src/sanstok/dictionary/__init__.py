"""The dictionary: words, meanings in Hindi and English, search in any script and form."""

from __future__ import annotations

from typing import Any

from .lookup import lookup_form
from .search import search
from .store import by_lemma, common, get, topics

__all__ = ["build", "by_lemma", "common", "fetch", "get", "lookup_form", "search", "topics", "warm"]


def build(progress=None, **options: Any) -> dict[str, Any]:
    """Make data/dictionary.db from the downloaded sources and content/glosses. Returns a report of what is in it."""
    from .building import build as run
    return run(progress, **options)


def fetch(progress=None, **options: Any) -> None:
    """Download the open sources that `build` reads into data/sources."""
    from .fetching import fetch as run
    run(progress, **options)


def warm() -> None:
    """Open everything that the first question would have to wait for (half a second). Call it once when the program starts."""
    lookup_form("devAH")
    lookup_form("sundaratA")
    search("water")

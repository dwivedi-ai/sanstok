"""Lines of the library: sayings, passages and idioms. They are not corrected; what old writers chose stands."""

from __future__ import annotations

import re
from functools import lru_cache

from .. import library

_STOPS = re.compile(r"[.|;?!…\n]+")
_NASAL = re.compile(r"[mNYRn](?=[kKgGcCjJwWqQtTdDpPbB])|m$")
_LONGEST = 8                                                 # lines of a passage that may be typed as one sentence


def is_known(slp1: str) -> bool:
    return _plain(slp1) in _lines()


def _plain(slp1: str) -> str:
    """Letters only; a nasal before a stop and a final m are written in more than one way."""
    return _NASAL.sub("M", re.sub(r"[^A-Za-z]", "", slp1))


@lru_cache(maxsize=1)
def _lines() -> frozenset[str]:
    texts = [x.text.slp1 for x in library.sayings()] + [x.text.slp1 for x in library.passages()]
    texts += [x for i in library.idioms() for x in (i.example.text.slp1 if i.example else "", i.present.slp1 if i.present else "")]
    out: set[str] = set()
    for text in texts:
        parts = [p for p in map(_plain, _STOPS.split(text)) if p]
        out.update("".join(parts[a:b]) for a in range(len(parts)) for b in range(a + 1, min(len(parts), a + _LONGEST) + 1))
    return frozenset(out)

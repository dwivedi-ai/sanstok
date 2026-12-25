"""How Sanskrit-like a string of sounds is, from letter triples in the lemmas of the Digital Corpus of Sanskrit.

Used only to rank guesses (which roman scheme? which long vowels?), never to judge a word.
`triples.json` holds costs (-10 log2 p) and was made by `train` from dictionary.csv of the DCS (CC BY 4.0).
"""

from __future__ import annotations

import json
import math
from collections import Counter
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path

START = "^"
_FILE = Path(__file__).with_name("triples.json")
_SHORTER = 25                                      # price of falling back to a shorter context
_NEVER = 160                                       # a pair of sounds that no lemma has


@lru_cache(maxsize=1)
def _costs() -> dict[str, dict[str, int]]:
    return json.loads(_FILE.read_text(encoding="utf-8"))["costs"]


@lru_cache(maxsize=65536)
def step(before: str, sound: str) -> int:
    """Cost of `sound` after `before` (the last two sounds, `^` for the start of a word)."""
    costs = _costs()
    paid = 0
    while before:
        cost = costs.get(before, {}).get(sound)
        if cost is not None:
            return paid + cost
        before, paid = before[1:], paid + _SHORTER
    return _NEVER


def cost(word: str) -> int:
    """Total cost of a word; lower is more likely."""
    padded = START + word
    return sum(step(padded[max(0, i - 2) : i], padded[i]) for i in range(1, len(padded)))


def train(words: Iterable[str], least: int = 3) -> dict[str, dict[str, int]]:
    counts: dict[str, Counter[str]] = {}
    for word in words:
        padded = START + word
        for i in range(1, len(padded)):
            for size in (1, 2):
                if i >= size:
                    counts.setdefault(padded[i - size : i], Counter())[padded[i]] += 1
    costs = {}
    for context, following in sorted(counts.items()):
        total = sum(following.values())
        kept = {c: round(-10 * math.log2(n / total)) for c, n in sorted(following.items()) if n >= least}
        if kept:
            costs[context] = kept
    return costs

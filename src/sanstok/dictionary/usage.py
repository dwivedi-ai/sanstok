"""How common a word is. Asks `sanstok.corpus`; until that is built, falls back on the sense-tagged counts."""

from __future__ import annotations

import logging
import math
from collections.abc import Callable
from typing import Any

from ..contracts import VerbSpec
from . import keys, spec
from .merge import Word

log = logging.getLogger(__name__)
_TOP = math.log1p(60000)
_CORE = {1: 0.95, 2: 0.86, 3: 0.77, 4: 0.68, 5: 0.6}
_RANK_LEVEL = ((1000, 2), (2500, 3), (6000, 4), (15000, 5))
_LOWEST = {1: 1000, 2: 2500, 3: 6000, 4: 15000}


def _corpus() -> Any:
    try:
        from .. import corpus
        corpus.lemma_count("deva")
        return corpus
    except Exception as error:                      # not written yet, or its data are not built
        log.warning("no corpus counts, using sense-tagged counts instead: %r", error)
        return None


class _Uses:
    """Uses of each word of the corpus, given out once.

    The corpus numbers its words like the DCS word list, so homonyms are counted apart. A number that the list prints
    without a meaning has no row here; its uses go to the first word that has the same spelling and kind.
    """

    def __init__(self, corpus: Any, words: list[Word]) -> None:
        self._corpus = corpus
        spelled = {(r.spelled or r.lemma, r.pos) for w in words for r in w.rows if r.src == "dcs"}
        self._count = {str(h.id): h.count for lemma, pos in sorted(spelled) for h in corpus.homonyms(lemma, pos)}
        self._given = {r.ref for w in words for r in w.rows if r.src == "dcs"}

    def of_rows(self, word: Word) -> int:
        return sum(self._count.get(r.ref, 0) for r in word.rows if r.src == "dcs")

    def left_over(self, word: Word) -> int:
        if word.pos == "v":                                  # verbs spelled alike may be different roots
            return 0
        kind = "n" if word.pos == "name" else word.pos       # asked for a kind it lacks, the corpus answers with another
        free = [h for h in self._corpus.homonyms(word.lemma, kind) if h.pos == kind and str(h.id) not in self._given]
        self._given.update(str(h.id) for h in free)
        return sum(h.count for h in free)


def counts(words: list[Word]) -> tuple[dict[str, int], str, Callable[[Word], int]]:
    """Entry id -> occurrences, where the numbers come from, and what is left for a word that comes later."""
    corpus = _corpus()
    if corpus is None:
        return {w.id: w.tagged for w in words}, "dcs sense tags", lambda _: 0
    uses = _Uses(corpus, words)
    out = {w.id: uses.of_rows(w) for w in words}
    counted = {(keys.fold(w.lemma), w.pos) for w in words if out[w.id]}
    # Our own words first, then those with most uses; a word that no list numbers is asked for by its spelling.
    for w in sorted(words, key=lambda w: (w.core is None, -out[w.id], w.id)):
        if out[w.id] or w.core is None or (keys.fold(w.lemma), w.pos) in counted:
            out[w.id] += uses.left_over(w)
        else:
            made, _ = spec.verb(w) if w.pos == "v" else (None, "")
            out[w.id] = corpus.verb_count(VerbSpec(**made)) if made else corpus.lemma_count(w.lemma, w.pos)
            uses.left_over(w)                                # they are in the number just taken
    return out, "corpus", uses.left_over


def popularity(level: int | None, count: int) -> float:
    """0..1. Our own everyday words stand above anything that is merely frequent in the epics."""
    seen = min(1.0, math.log1p(count) / _TOP)
    if level is None:
        return round(0.75 * seen, 4)
    return round(min(1.0, _CORE[level] + 0.08 * seen), 4)


def level_of(rank: int | None) -> int | None:
    """For words outside our own list. A beginner's words are all in it, so nothing here is level 1."""
    if rank is None:
        return None
    return next((level for limit, level in _RANK_LEVEL if rank <= limit), None)


def ranks(count: dict[str, int], level: dict[str, int] | None = None) -> dict[str, int]:
    """Place among the words of the corpus, 1 = the commonest. With `level` a word of our own list stands no lower than the words of
    its level do: CAtrA "student", which the old texts lack, is still an everyday word."""
    ordered = sorted((i for i, c in count.items() if c), key=lambda i: (-count[i], i))
    out = {i: n for n, i in enumerate(ordered, 1)}
    for i, its in (level or {}).items():
        if lowest := _LOWEST.get(its):
            out[i] = min(out.get(i, lowest), lowest)
    return out

"""Makes data/reader.msgpack: how often each string stands in the corpus as a word, as the last member of a compound, and as
an earlier member, and what the words were taken for. Run it after the corpus is built; it takes about three minutes.

The test sentences are left out: `corpus.sentences` never gives the held-out ones, and the development ones are skipped.
Vedic texts only show that a word exists. Their counts would mislead: there A, pra and vi are words of their own.
The corpus lists the a- of a-kfta and the su- of su-kfta as words; here they are members like any other.
"""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from collections.abc import Callable
from functools import lru_cache
from typing import Any

import msgpack

from .. import corpus
from ..contracts import Features
from ..paths import data_dir
from ..sandhi import pausa

Progress = Callable[[str, float], None]
FORMAT = 3
KINDS = ("free", "last", "member")
ONLY_MEMBERS = {"a", "an", "su"}


def development_ids() -> set[int]:
    return {s.id for prose in (True, False) for classical in (True, False)
            for s in corpus.gold_sample(10_000, prose=prose, classical=classical)}


@lru_cache(maxsize=None)
def _alone(member: str) -> str:
    return pausa(member)


class _Tally:
    def __init__(self) -> None:
        self.counts: dict[str, Counter[str]] = {kind: Counter() for kind in KINDS}
        self.vedic: dict[str, set[str]] = {kind: set() for kind in KINDS}
        self.uses: Counter[tuple[str, int, int, bool]] = Counter()              # form, DCS id of its word, its features, ends a compound
        self.lemmas: dict[int, str] = {}
        self.features: list[Features] = []
        self.numbers: dict[int, int] = {}                                       # the corpus hands out one object per tag
        self.lemma_of: dict[str, Counter[str]] = defaultdict(Counter)

    def add(self, sentence: corpus.GoldSentence) -> None:
        inside = False
        for word in sentence.words:
            member = word.member or word.form in ONLY_MEMBERS
            kind = "member" if member else "last" if inside else "free"
            ends_compound, inside = inside, member
            if not member and not word.seen:
                continue
            if sentence.work.genre == "veda":
                self.vedic[kind].add(_alone(word.form) if member else word.form)
                continue
            form = _alone(word.form) if member else word.form           # tad-, vAc- and manas-, where `sandhi` hands over tat, vAk, manaH
            self.counts[kind][form] += 1
            if not member:
                self.lemmas[word.lemma_id] = word.lemma
                self.uses[word.form, word.lemma_id, self.number(word.features), ends_compound] += 1
            elif word.features.krt is None:                  # kfta stays kfta: it is a word of its own
                self.lemma_of[form][word.lemma] += 1

    def number(self, features: Features) -> int:
        n = self.numbers.get(id(features))
        if n is None:
            n = self.numbers[id(features)] = len(self.features)
            self.features.append(features)
        return n

    def body(self) -> dict[str, Any]:
        for kind, counter in self.counts.items():
            counter.update(self.vedic[kind] - counter.keys())
        words = sorted(w for w in set().union(*self.counts.values()) if w.isalpha() or "~" in w)
        uses: dict[str, list[str]] = defaultdict(list)
        for form, lemma, features in dict.fromkeys(use[:3] for use, _ in self.uses.most_common()):
            free, last = (self.uses[form, lemma, features, ends] for ends in (False, True))
            uses[form].append(f"{lemma} {features} {free} {last}")
        return {
            "format": FORMAT, "words": "\n".join(words), "uses": "\n".join(" ".join(uses.get(w, ())) for w in words),
            **{kind: array("I", (counter[w] for w in words)).tobytes() for kind, counter in self.counts.items()},
            "lemmas": self.lemmas, "features": [f.model_dump(exclude_defaults=True) for f in self.features],
            "lemma_of": {form: best for form, seen in self.lemma_of.items() if (best := seen.most_common(1)[0][0]) != form},
        }


def build(progress: Progress = lambda say, share: None) -> None:
    skip = development_ids()
    tally = _Tally()
    lines = max(1, sum(w.lines for w in corpus.works()))
    for n, sentence in enumerate(corpus.sentences()):
        if n % 50_000 == 0:
            progress("Counting words", n / lines)
        if sentence.id not in skip:
            tally.add(sentence)
    target = data_dir() / "reader.msgpack"
    draft = target.with_suffix(".part")
    draft.write_bytes(msgpack.packb(tally.body()))
    draft.replace(target)
    progress("The reader is ready", 1.0)

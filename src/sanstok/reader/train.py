"""Learns weights.json from the analysed sentences of the corpus. Run by hand, only when `rank` changes:

    python -m sanstok.reader.train extract FILE [--shard 0 --of 2]      analyse training sentences and keep the choices
    python -m sanstok.reader.train extract FILE --verb-or-noun          the same for sentences with gacCataH, vadanti, pacate ...
    python -m sanstok.reader.train learn FILE...                        write weights.json

A conditional random field over the words of a sentence, trained by small steps: raise the preferences that the right readings
have more often than all readings do. A score is then a power of ten: a reading one point better is ten times as likely. Words are
cut as in the corpus, so only the choice of analysis is learned. Sentences with a form that can be a verb or a noun are few in an
even spread, so more of them are added; they are chosen by the form, never by what it is there, which would teach a false balance. A sentence never counts itself: its own words are taken out of the
counts first. Test sentences are never used (see `make`).
"""

from __future__ import annotations

import argparse
import json
import pickle
import random
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from functools import lru_cache
from itertools import pairwise
from math import exp, log, log10
from pathlib import Path

from .. import corpus
from ..contracts import Analysis
from ..corpus import CorpusWord, GoldSentence
from . import analysis, lexicon, rank
from .attested import same_form, same_word
from .make import development_ids

Choice = tuple[rank.Tag, float, float, bool]                 # tag, dictionary estimate, uses in the corpus, agrees with the corpus
ROUNDS = 6
SHRINK = 0.002                                               # pulls every weight towards 0
COMMON = 5                                                   # a preference met less often than this is not learned


def agrees(a: Analysis, w: CorpusWord) -> bool:
    return same_form(a.features, w.features) and same_word(a, w.form, w.lemma, w.lemma_id, w.features)


# ------------------------------------------------------------------ training sentences

def material(prose: bool, wanted: int, shard: int, of: int) -> Iterator[GoldSentence]:
    """An even spread over the texts, chosen by number so that nothing has to be held in memory."""
    skip = development_ids()
    texts = [w for w in corpus.works() if w.genre != "veda" and (w.register != "verse" if prose else w.register != "prose")]
    every = max(1, sum(w.lines for w in texts) // (wanted * of * 2))
    for work in texts:
        for s in corpus.sentences(work.title.en, prose=prose):
            if s.id // of % every == 0 and s.id % of == shard and s.complete and s.id not in skip and 3 <= len(s.words) <= 16:
                yield s


def verb_or_noun(one_in: int = 6) -> Iterator[GoldSentence]:
    """Sentences with a dual verb form or a form that is also a noun or participle, whatever it is in that sentence."""
    skip, forms, found = development_ids(), _verb_or_noun_forms(), 0
    for work in corpus.works():
        if work.genre == "veda":
            continue
        for prose in (True, False):
            for s in corpus.sentences(work.title.en, prose=prose):
                if s.complete and 3 <= len(s.words) <= 16 and any(w.form in forms and not w.member for w in s.words):
                    found += 1
                    if found % one_in == 0 and s.id not in skip:
                        yield s


def _verb_or_noun_forms() -> set[str]:
    found = set()
    for word in (w.decode() for w in lexicon.tables().words):
        if any(u.free and u.features.lakara and (u.features.person, u.features.number) == (3, 2) for u in lexicon.uses(word)):
            found.add(word)
        elif word.endswith(_THIRD_PERSON):
            can_be = [a.features for a in analysis.every(word)]
            if any(f.lakara and f.person == 3 for f in can_be) and any(f.case for f in can_be):
                found.add(word)
    return found


_THIRD_PERSON = ("taH", "nti", "ate", "ati", "te", "AstAm")


def choices(s: GoldSentence) -> list[list[Choice]]:
    out, members = [], 0
    for w in s.words:
        if w.member:
            members += 1
            continue
        listed = [(rank.tag(a), p, n, agrees(a, w)) for a, p, n in _evidence(w.form, members > 0)]
        out.append(listed)
        members = 0
    return out


@lru_cache(maxsize=3_000)
def _evidence(form: str, inside: bool) -> list[tuple[Analysis, float, float]]:
    found = analysis.evidence(analysis.standard(form), last=inside)
    if inside:
        found = [(a, n) for a, n in found if a.features.case or a.features.pos == "ind"]
    weighed = [(a, p, n) for (a, n), p in zip(found, analysis.expected(found), strict=True)]
    return sorted(weighed, key=lambda x: -(x[2] + analysis.SMOOTH * x[1]))[: rank.CONSIDERED]


def extract(target: Path, sentences: Iterable[GoldSentence]) -> None:
    kept = [c for s in sentences if (c := choices(s))]
    target.write_bytes(pickle.dumps(kept))
    print(len(kept), "sentences")


# ------------------------------------------------------------------ learning

class Lesson:
    """A sentence with its preferences as numbers. `own[i][k]` for word i read as its k-th analysis; `links[i]` for neighbours."""

    def __init__(self, sentence: list[list[Choice]], index: dict[str, int]) -> None:
        words = [w for w in map(_without_itself, sentence) if w[0]]
        tags = [t for t, _ in words]
        self.good = [g if any(g) else [True] * len(g) for _, g in words]
        self.evidence = [[t.evidence for t in ts] for ts in tags]
        view = rank.sketch(tags)
        self.own = [[tuple(_number(f, index) for f in rank.alone(t, i, len(tags), view)) for t in ts] for i, ts in enumerate(tags)]
        self.chain = [i for i, ts in enumerate(tags) if any(t.kind != "i" for t in ts)]
        self.links = [
            [[_numbers(rank.together(rank.shape(a), rank.shape(b), j == i + 1), index) for b in tags[j]] for a in tags[i]]
            for i, j in pairwise(self.chain)
        ]


def _without_itself(listed: list[Choice]) -> tuple[list[rank.Tag], list[bool]]:
    counted = [max(0.0, n - 1) if good else n for _, _, n, good in listed]
    whole = sum(counted) + analysis.SMOOTH
    tags = [t._replace(evidence=log10((n + analysis.SMOOTH * p) / whole + rank.FLOOR)) for (t, p, _, _), n in zip(listed, counted, strict=True)]
    return tags, [good for *_, good in listed]


def _number(name: str, index: dict[str, int]) -> int:
    return index.setdefault(name, len(index))


_known_numbers: dict[tuple[str, ...], tuple[int, ...]] = {}  # neighbours touch the same few sets again and again


def _numbers(names: tuple[str, ...], index: dict[str, int]) -> tuple[int, ...]:
    if names not in _known_numbers:
        _known_numbers[names] = tuple(_number(f, index) for f in names)
    return _known_numbers[names]


def _expect(lesson: Lesson, w: list[float], only_good: bool, sign: float, change: dict[int, float]) -> None:
    """Adds, for every preference, how often it is met under the present weights: in all readings, or in the right ones."""
    alone = []
    for good, evidence, own in zip(lesson.good, lesson.evidence, lesson.own, strict=True):
        scores = [w[0] * e + sum(w[f] for f in fs) for e, fs in zip(evidence, own, strict=True)]
        top = max(scores)
        alone.append([exp(s - top) if g or not only_good else 0.0 for s, g in zip(scores, good, strict=True)])
    chances = [[p / sum(ps) for p in ps] for ps in alone]
    if len(lesson.chain) > 1:
        _along_the_chain(lesson, w, alone, chances, sign, change)
    for evidence, own, ps in zip(lesson.evidence, lesson.own, chances, strict=True):
        for e, fs, p in zip(evidence, own, ps, strict=True):
            if p > 1e-6:
                change[0] += sign * p * e
                for f in fs:
                    change[f] += sign * p


def _along_the_chain(lesson: Lesson, w: list[float], alone: list[list[float]], chances: list[list[float]], sign: float, change: dict[int, float]) -> None:
    """Forward and backward over the words that agree with one another."""
    ties = [[[exp(sum(w[f] for f in fs)) for fs in row] for row in link] for link in lesson.links]
    own = [alone[i] for i in lesson.chain]
    ahead = [own[0]]
    for tie, ps in zip(ties, own[1:], strict=True):
        row = [p * sum(a * t[k] for a, t in zip(ahead[-1], tie, strict=True)) if p else 0.0 for k, p in enumerate(ps)]
        whole = sum(row) or 1.0
        ahead.append([x / whole for x in row])
    behind = [1.0] * len(own[-1])
    chances[lesson.chain[-1]] = _shares([a * b for a, b in zip(ahead[-1], behind, strict=True)])
    for n in range(len(ties) - 1, -1, -1):
        coming = [p * b for p, b in zip(own[n + 1], behind, strict=True)]
        pairs = [[a * t * c for t, c in zip(row, coming, strict=True)] if a else None for a, row in zip(ahead[n], ties[n], strict=True)]
        whole = sum(sum(row) for row in pairs if row) or 1.0
        for row, names in zip(pairs, lesson.links[n], strict=True):
            for p, fs in zip(row or (), names):
                if p > 1e-6 * whole:
                    for f in fs:
                        change[f] += sign * p / whole
        behind = _shares([sum(t * c for t, c in zip(row, coming, strict=True)) for row in ties[n]])
        chances[lesson.chain[n]] = _shares([sum(row) if row else 0.0 for row in pairs])


def _shares(row: list[float]) -> list[float]:
    whole = sum(row) or 1.0
    return [x / whole for x in row]


def learn(files: Iterable[Path]) -> dict[str, float]:
    index = {"evidence": 0}
    lessons = [Lesson(s, index) for f in files for s in pickle.loads(f.read_bytes())]
    met = Counter(f for x in lessons for own, good in zip(x.own, x.good, strict=True) for fs, g in zip(own, good, strict=True) if g for f in fs)
    w = [0.0] * len(index)
    w[0] = log(10)                                           # evidence is a power of ten
    total = [0.0] * len(index)
    print(len(lessons), "sentences,", len(index), "preferences", flush=True)
    for turn in range(ROUNDS):
        random.Random(turn).shuffle(lessons)
        rate = 0.05 / (1 + turn)
        for x in lessons:
            change: dict[int, float] = defaultdict(float)
            _expect(x, w, True, 1.0, change)
            _expect(x, w, False, -1.0, change)
            for f, d in change.items():
                w[f] += rate * (d - SHRINK * w[f]) if f else 0.1 * rate * d
        if turn >= ROUNDS // 2:
            total = [t + v for t, v in zip(total, w, strict=True)]
        print("round", turn + 1, "evidence", round(w[0] / log(10), 3), flush=True)
    rounds = ROUNDS - ROUNDS // 2
    kept = {name: total[n] / rounds / log(10) for name, n in index.items() if met[n] >= COMMON or not n or n not in met}
    return {name: round(value, 3) for name, value in sorted(kept.items()) if abs(value) > 0.01}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", choices=["extract", "learn"])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--of", type=int, default=1)
    parser.add_argument("--wanted", type=int, default=4000)
    parser.add_argument("--verb-or-noun", action="store_true")
    args = parser.parse_args()
    if args.what == "extract":
        spread = (s for prose in (True, False) for s in material(prose, args.wanted, args.shard, args.of))
        extract(args.files[0], verb_or_noun() if args.verb_or_noun else spread)
    else:
        rank.WEIGHTS.write_text(json.dumps(learn(args.files), indent=0, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

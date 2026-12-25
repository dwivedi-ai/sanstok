"""A whole text: sentences, words, analyses, and how sure we are.

Between two chunks sandhi may have changed both edges, so a group is read from left to right with every permitted reading of
each space, and the few cheapest ways are kept (`_group`). `rank` then looks at how the words fit together.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from heapq import nsmallest
from itertools import product

from .. import sandhi
from ..contracts import Analysis, Features, Reading, RuleRef, Sa, Sentence, Word, sa
from ..text import deva, detect, normalize
from ..text.sounds import VOWELS
from . import analysis, lexicon, rank
from .layout import Block, Chunk, Variant, blocks
from .seams import borders, habit, last_shapes
from .segment import HOPELESS, LONGEST_CHUNK, Path, Piece, segment
from .tokens import pieces

KEPT = 6                                                     # ways kept while reading a group, and compared at the end
ALTERNATIVES = 3
_PLAINLY_ONE_WORD = 4.5                                      # a chunk that is a word this common is not cut up
_ONLY_BY_RULE = 7.0
_LONG = 14


@dataclass(frozen=True, slots=True)
class Found:
    """A word before it is analysed."""
    text: str
    start: int
    end: int
    members: tuple[str, ...]
    last: str                                                # the last member, or the word itself
    known: bool
    rules: tuple[str, ...]
    analyses: tuple[Analysis, ...] | None = None             # set for digits and foreign words


@dataclass(frozen=True, slots=True)
class Way:
    cost: float
    words: tuple[Found, ...]


def read(text: str, script: str | None = None) -> Reading:
    """Sentences with their words, sandhi undone, each word with all its analyses, the likeliest reading chosen."""
    script = script or detect(text)
    tokens = pieces(text, script)
    parts = blocks(tokens, script)
    prices = habit([c.variants[0].slp1 for c in g if c.variants] for block in parts for g in block.groups)
    return Reading(text=text, script=script, tokens=tokens, sentences=[_sentence(text, b, prices) for b in parts])


# ------------------------------------------------------------------ groups

def _group(text: str, chunks: list[Chunk], prices: dict[str, float]) -> list[Way]:
    if len(chunks) == 1 and chunks[0].kind != "word":
        return [Way(0.0, (_special(text, chunks[0]),))]
    chunks = _whole_perfects(chunks)
    ways: dict[tuple[int, str, int], list[Way]] = {(v, variant.slp1, 0): [Way(variant.price, ())] for v, variant in enumerate(chunks[0].variants)}
    for n, chunk in enumerate(chunks):
        following: dict[tuple[int, str, int], list[Way]] = {}
        for (v, entry, skipped), so_far in ways.items():
            variant = chunk.variants[v]
            head = entry[: len(entry) - len(variant.slp1) + skipped]
            options = []
            if n + 1 == len(chunks):
                options += [((0, "", 0), b, 0.0) for b in last_shapes(variant.slp1)]
            else:
                for w, right in enumerate(chunks[n + 1].variants):
                    options += [((w, b.right, b.skipped), b, right.price + prices[b.manner]) for b in borders(variant.slp1, right.slp1)]
            cores = {b.left: head + b.left[skipped:] for _, b, _ in options if b.kept >= skipped}
            cut = _cuts(tuple(dict.fromkeys(cores.values())))
            for key, b, price in options:
                for path in cut.get(cores.get(b.left, ""), ()):
                    if b.only and path.pieces[-1].text != b.only:
                        continue
                    joins = sum(not p.member for p in path.pieces) - 1
                    words = _found(path, variant.spans, len(variant.slp1), skipped - len(head), b.rules)
                    more = path.cost + b.price + price + joins * prices["joined"]
                    following.setdefault(key, []).extend(Way(w.cost + more, w.words + words) for w in so_far)
        ways = {key: nsmallest(KEPT, found, key=lambda w: w.cost) for key, found in following.items()}
    return nsmallest(KEPT, (w for found in ways.values() for w in found), key=lambda w: w.cost)


_PERFECT_HELPERS = ("Asa", "AsatuH", "AsuH", "cakAra", "cakratuH", "cakruH", "cakre", "cakrAte", "cakrire", "baBUv")


def _whole_perfects(chunks: list[Chunk]) -> list[Chunk]:
    """cintayAm Asa is one verb in two words. It is read as one Word, whose surface has a space in it."""
    out: list[Chunk] = []
    for chunk in chunks:
        before = out[-1] if out else None
        joined = [
            Variant(normalize(a.slp1[:-1] + "M" + b.slp1) if b.slp1[0] not in VOWELS else a.slp1[:-1] + "m" + b.slp1, a.spans + b.spans, a.price + b.price)
            for a, b in product(before.variants if before else (), chunk.variants)
            if a.slp1.endswith(("Am", "AM", "AY")) and b.slp1.startswith(_PERFECT_HELPERS) and lexicon.is_verb_form(a.slp1[:-1] + "mAsa")
        ]
        if joined:
            out[-1] = Chunk(before.start, chunk.end, f"{before.text} {chunk.text}", joined)
        else:
            out.append(chunk)
    return out


def _cuts(cores: tuple[str, ...]) -> dict[str, tuple[Path, ...]]:
    """Readings of one chunk for each shape its edges may have had. A plain common word is taken as it stands."""
    whole = {core: _whole_cost(core) for core in cores}
    settled = any(c is not None and c <= _PLAINLY_ONE_WORD and lexicon.is_attested(core) for core, c in whole.items())
    out = {}
    for core in cores:
        price = whole[core]
        one_word = () if price is None else (Path(price, (Piece(core, 0, len(core), False, True),)),)
        if not settled or len(core) > _LONG:
            others = [path for path in segment(core) if len(path.pieces) > 1 or not one_word]
            one_word = tuple(sorted([*one_word, *others], key=lambda path: path.cost)[:KEPT])
        if one_word:
            out[core] = one_word
    return out


def _whole_cost(word: str) -> float | None:
    price = lexicon.dictionary_cost(word)
    if price is None and len(word) <= _LONG and any(a.source != "guess" for a in analysis.simple(word)):
        return _ONLY_BY_RULE                                 # no list has it, but its stem and our tables make it
    return price


def _found(path: Path, spans: tuple[tuple[int, int], ...], size: int, shift: int, rules: tuple[str, ...]) -> tuple[Found, ...]:
    """Pieces with their places in the text; members of a compound become one word."""
    out = []
    members: list[Piece] = []
    for n, piece in enumerate(path.pieces):
        if piece.member:
            members.append(piece)
            continue
        first = members[0] if members else piece
        is_last = n + 1 == len(path.pieces)
        start = min(max(0, first.start + shift), size - 1) if first.start else 0
        end = size if is_last else min(size, max(start + 1, piece.end + shift))
        text = _joined(members, piece) if members else piece.text
        out.append(Found(text, spans[start][0], spans[end - 1][1], tuple(m.text for m in members), piece.text, piece.known,
                         rules if is_last else piece.rules))
        members = []
    return tuple(out)


@lru_cache(maxsize=4_000)
def _joined_text(parts: tuple[str, ...]) -> str:
    text = parts[0]
    for part in parts[1:]:
        text = sandhi.join(text, part, context="compound")[0].text
    return text


def _joined(members: list[Piece], last: Piece) -> str:
    return _joined_text((*(m.text for m in members), last.text))


# ------------------------------------------------------------------ digits, foreign words, words with hyphens

def _special(text: str, chunk: Chunk) -> Found:
    raw = text[chunk.start : chunk.end]
    if chunk.kind == "digit":
        return Found(raw, chunk.start, chunk.end, (), raw, True, (), _number(raw))
    if chunk.kind == "parts":                                # rAma-lakzmaRO: the writer shows the members
        *members, last = [p.variants[0].slp1 for p in chunk.parts]
        last = last_shapes(last)[0].left
        return Found(_joined_text((*members, last)), chunk.start, chunk.end, tuple(members), last, True, ())
    return Found(raw, chunk.start, chunk.end, (), raw, False, (), ())


@lru_cache(maxsize=1_000)
def _number(raw: str) -> tuple[Analysis, ...]:
    """A number in digits stands for its number word, in whatever case the sentence needs."""
    digits = raw.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    if not digits.isdigit():
        return (Analysis(lemma=_plain_sa(raw), entry_id=None, features=Features(pos="num"), score=1.0, source="library"),)
    value = int(digits)
    try:
        lemma = sa(sandhi.cardinal(value)[0].stem) if 0 < value < 10**6 else _plain_sa(raw)
    except (ValueError, AttributeError):
        lemma = _plain_sa(raw)
    number = value if value in (1, 2) else 3 if value < 19 else None
    return (Analysis(lemma=lemma, entry_id=None, features=Features(pos="num", number=number), score=1.0, source="library"),)


def _plain_sa(raw: str) -> Sa:
    return Sa(slp1=raw, deva=deva(raw), iast=raw)


# ------------------------------------------------------------------ sentences

def _sentence(text: str, block: Block, prices: dict[str, float]) -> Sentence:
    per_group = [_group(text, g, prices) for g in block.groups]
    best = [ways[0] for ways in per_group]
    whole = [Way(sum(w.cost for w in best), tuple(f for w in best for f in w.words))]
    for n, ways in enumerate(per_group):                     # other readings differ from the best in one group only
        for way in ways[1:]:
            changed = [*best[:n], way, *best[n + 1 :]]
            whole.append(Way(sum(w.cost for w in changed), tuple(f for w in changed for f in w.words)))
    limit = whole[0].cost + HOPELESS
    likely = [way for way in nsmallest(KEPT, whole, key=lambda w: w.cost) if way.cost <= limit]
    candidates = [(way.cost, [(f, _analyses(f)) for f in way.words]) for way in likely]
    ranked = rank.order(candidates, no_subject=prices["joined"])
    top = ranked[0]
    others = [r for r in ranked[1:] if r.score > top.score - rank.WORTH_SHOWING][:ALTERNATIVES]
    given_up = any(len(f.text) > LONGEST_CHUNK for f, _ in top.words)
    return Sentence(
        start=block.start, end=block.end, words=_words(text, top), score=round(top.score, 3),
        alternatives=[_words(text, r) for r in others],
        certain=not given_up and not any(r.score > top.score - rank.CLOSE for r in others),
    )


def _analyses(f: Found) -> tuple[Analysis, ...]:
    if f.analyses is not None:
        return f.analyses
    if f.members:
        return _compound_analyses(f.members, f.last)
    return analysis.every(analysis.standard(f.text)) if f.known else analysis.simple(f.text)


@lru_cache(maxsize=1_000)
def _compound_analyses(members: tuple[str, ...], last: str) -> tuple[Analysis, ...]:
    return tuple(analysis.compound(members, last)[: analysis.MOST])


def _words(text: str, ranked: rank.Ranked) -> list[Word]:
    out = []
    for index, ((f, analyses), chosen) in enumerate(zip(ranked.words, ranked.chosen, strict=True)):
        shown = sa(f.text) if f.analyses is None else _plain_sa(f.text)
        out.append(Word(index=index, start=f.start, end=f.end, text=shown, surface=text[f.start : f.end], analyses=[a.model_copy() for a in analyses],
                        chosen=chosen, sandhi=[RuleRef(id=r) for r in f.rules]))
    return out

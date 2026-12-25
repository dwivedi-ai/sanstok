"""Taking a joined text apart: the exact inverse of `join`.

Nothing here states a rule. Candidate pairs come from tables made by running the forward rules, and each candidate is
kept only if joining it again gives the text that was there.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from ..text.sounds import CONSONANTS, FINALS, LETTERS, VOWELS
from . import lists as L
from .edges import edits, with_plain_n
from .joining import all_edits, is_special, trigger_open
from .prefixes import is_prefix
from .shapes import CONTEXTS, NONE, Context, Edit, Flags, Split

_LEFT_END = frozenset(VOWELS + FINALS + "R")
_REACH = 7                                                           # sounds after the cut that can matter
_FLAGS: tuple[Flags, ...] = (NONE, frozenset({"r_final"}), frozenset({"dual"}), frozenset({"particle"}))
_HAS_A: Flags = frozenset({"has_A"})


class _Piece(NamedTuple):
    """One way to read chunk[i:i + size]: the first word ended in `tail`, the second began with `head`."""
    tail: str
    size: int
    head: str
    mid: str                                                         # as `join` writes it
    rules: tuple[str, ...]
    flags: Flags
    usual: bool


def splits(chunk: str, i: int, context: Context | None = None) -> list[Split]:
    """Every pair of words whose join is `chunk` with the seam at `i` (the `at` of a `Joined`).

    Without `context`, all four are tried and `Split.contexts` says where each pair can stand; "prefix" is then
    reported only for real verb prefixes. Give the text from the start of the first word: some rules depend on whole
    words (saH, punaH). Words come back in pause form.

    Spacing is free: ity Aha and ityAha, te 'pi and te'pi, rAmo gacCati and rAmogacCati are read alike, and
    `Split.usual_spacing` tells whether the text has the spaces common print would have (between words, if the pair can
    stand in a sentence).
    """
    if not 0 <= i <= len(chunk):
        return []
    found: dict[tuple, Split] = {}
    for ctx in CONTEXTS if context is None else (context,):
        if ctx == "inside":
            from .inner_splits import split_inside
            results = split_inside(chunk, i)
        elif ctx == "prefix" and context is None and not _may_be_prefix(chunk, i):
            continue
        else:
            results = _outside(chunk, i, ctx, strict=context is None)
        for s in results:
            key = (s.left, s.right, s.flags, s.right_flags)
            old = found.get(key)
            if old is None:
                found[key] = s
            elif ctx not in old.contexts:
                found[key] = old._replace(contexts=(*old.contexts, ctx))
    return list(found.values())


def _outside(chunk: str, i: int, context: Context, strict: bool) -> Iterator[Split]:
    before, after = chunk[max(0, i - 2) : i], chunk[i : i + _REACH]
    if before.endswith(" "):
        return
    word_start = chunk.rfind(" ", 0, i) + 1
    for p in _pieces(before, after, context) if context != "prefix" else ():     # prefixes: all by word lists, below
        left, right = chunk[:i] + p.tail, p.head + chunk[i + p.size :]
        first, second = left[word_start:], right.partition(" ")[0]
        if not is_special(first, second, context):
            yield Split(left, right, p.rules, (context,), i, i + p.size, p.flags, NONE, p.usual)
    yield from _lexical(chunk, i, word_start, context, strict)


@lru_cache(maxsize=131072)
def _pieces(before: str, after: str, context: Context) -> tuple[_Piece, ...]:
    """What the sound rules alone allow here. Only two sounds on each side matter, so the answers repeat."""
    out: dict[tuple[str, int, str], _Piece] = {}
    for size, tail, head, mid, usual in _matches(_table(context), after):
        left, right = before + tail, head + after[size:]
        if not _can_end(left) or not right or right[0] not in LETTERS:
            continue
        for flags in _flags_for(left):
            rules = _found(edits(left[-2:], right[:2], context, flags), tail, mid, head)
            if rules is not None:
                out.setdefault((tail, size, head), _Piece(tail, size, head, mid, rules, flags, usual))
                break
    return tuple(out.values())


def _can_end(word: str) -> bool:
    if not word or word[-1] not in _LEFT_END:
        return False
    return word[-1] in VOWELS or len(word) > 1 and (word[-1] != "H" or word[-2] in VOWELS)


def _found(options, tail: str, mid: str, head: str) -> tuple[str, ...] | None:
    for e in options:
        if e.mid == mid and e.drop_a == len(tail) and e.drop_b == len(head):
            return e.rules
    return None


def _flags_for(left: str) -> tuple[Flags, ...]:
    if left[-1] == "H":
        return _FLAGS[:2]
    if left[-1] in "IUe":
        return (NONE, _FLAGS[2], _FLAGS[3]) if len(left) == 1 else (NONE, _FLAGS[2])
    return (NONE, _FLAGS[3]) if left[-1] == "o" or len(left) == 1 and left in VOWELS else (NONE,)


def _matches(table: dict[str, list[tuple[str, str, str, bool]]], after: str) -> Iterator[tuple[int, str, str, str, bool]]:
    for size in range(min(len(after), max(map(len, table))) + 1):
        for tail, head, mid, usual in table.get(after[:size], ()):
            yield size, tail, head, mid, usual


# ------------------------------------------------------------------ joins that depend on whole words

def _lexical(chunk: str, i: int, word_start: int, context: Context, strict: bool) -> Iterator[Split]:
    if context == "prefix" and strict and not _may_be_prefix(chunk, i):
        return
    seen = set()
    for size, tail, head, mid, usual in _matches(_word_table(context), chunk[i : i + 12]):
        left = chunk[:i] + tail
        first = left[word_start:]
        if not _can_end(first) or (context == "prefix" and strict and not is_prefix(first)):
            continue
        rest, gap, others = chunk[i + size :].partition(" ")
        for ending in _undone(first, rest, context):
            second = head + ending
            if not second or second[0] not in LETTERS:
                continue
            for b_flags in (NONE, _HAS_A) if tail in ("a", "A") and not mid and second[0] in "eoa" else (NONE,):
                if (left, second, b_flags) in seen or not is_special(first, second, context, b_flags):
                    continue
                hit = _rejoin(first, second, context, b_flags, chunk[word_start:i], mid + rest)
                if hit:
                    seen.add((left, second, b_flags))
                    rules, flags = hit
                    yield Split(left, second + gap + others, rules, (context,), i, i + size, flags, b_flags, usual)


def _rejoin(first: str, second: str, context: Context, b_flags: Flags, kept: str, rest: str) -> tuple[tuple[str, ...], Flags] | None:
    """Join the candidate again; it counts only if the same text comes out."""
    for flags in _flags_for(first):
        known = flags | ({"r_final"} if first in L.R_FINAL else NONE)
        for e in all_edits(first, second, context, known, b_flags):
            if first[: len(first) - e.drop_a] == kept and e.mid + second[e.drop_b :] == rest:
                return e.rules, flags
    return None


def _undone(first: str, rest: str, context: Context) -> list[str]:
    """The second word as it was before the first turned its s to z or its n to R."""
    if context == "sentence":
        return [rest]
    out = [rest]
    if context == "prefix":
        for at in (0, 1, 2):
            if rest[at : at + 1] == "z":
                back = {"w": "t", "W": "T", "R": "n"}.get(rest[at + 1 : at + 2], rest[at + 1 : at + 2])
                plain = rest[:at] + "s" + back + rest[at + 2 :]
                out += [plain, plain.replace("RR", "nn")] + with_plain_n(plain)
                break
    return list(dict.fromkeys(out + with_plain_n(rest))) if "R" in rest and (context == "prefix" or trigger_open(first)) else list(dict.fromkeys(out))


def _may_be_prefix(chunk: str, i: int) -> bool:
    start = chunk.rfind(" ", 0, i) + 1
    return chunk[start:i] in _prefix_stems()


# ------------------------------------------------------------------ the tables, made from the forward rules

def _spaced(e: Edit) -> str | None:
    """The same join with a space between the words, where writers put one: ity Aha, te 'pi, tac Cftva."""
    if e.mid.endswith(" "):
        return None
    if not e.drop_b:
        return e.mid + " "
    if e.mid and (e.mid[-1] == "'" or e.mid[-1] in CONSONANTS):
        return e.mid[:-1] + " " + e.mid[-1]
    return None


def _add(table: dict[str, list], a: str, b: str, e: Edit, context: Context) -> None:
    tail, head = a[len(a) - e.drop_a :], b[: e.drop_b]
    entries = {e.mid: True}
    if context == "sentence":
        other = _spaced(e) if not e.mid.endswith(" ") else e.mid[:-1]
        if other is not None:
            entries[other] = False
    for surface, usual in entries.items():
        entry = (tail, head, e.mid, usual)
        if entry not in table.setdefault(surface, []):
            table[surface].append(entry)


@lru_cache(maxsize=None)
def _table(context: Context) -> dict[str, list[tuple[str, str, str, bool]]]:
    """Text of the seam -> the edges that make it."""
    table: dict[str, list] = {"": []}
    tails = [*VOWELS, *("k" + v for v in VOWELS), *(v + "H" for v in "aAiIuUfeEoO"), *(v + c for v in "aAi" for c in "kwtpNnmR")]
    for tail, first in product(tails, VOWELS + CONSONANTS):
        for second in ("", *"atksyrvmnhl") if first in "cCwWtTkKpPSzsh" and tail[-1] not in VOWELS else ("",):
            for flags in _flags_for(tail):
                for e in edits(tail, first + second, context, flags):
                    _add(table, tail, first + second, e, context)
    return table


_SENTENCE_WORDS = [
    ("amI", "a"), ("aho", "a"), ("i", "a"), ("u", "iti"), ("kimu", "a"), ("saH", "ca"), *(("saH", v) for v in "aAiIuUfeEoO"),
    ("BoH", "a"), ("BoH", "g"), ("ahaH", "rUpa"), ("dviH", "ka"), ("praSAn", "ca"), ("mA", "Ca"),
    ("kAn", "kAn"), ("nFn", "pa"), ("a", "om"), ("A", "om"), ("kva", "eva"), ("vizRo", "iti"),
]
_COMPOUND_WORDS = [
    ("a", "a"), ("an", "a"), *(("go", v) for v in "aAiIuUfeEoO"),
    *(("ahan", b) for b in ("rUpa", "ga", "a", "ka", "ta", "ca", "sa", "ra", "wa", "ska", "pati", "Sa", "za")),
    ("ahaH", "pati"), ("svaH", "ga"), ("ayaH", "kAra"),
    ("catuH", "ka"), ("suKa", "fta"), ("A", "fta"), ("fRa", "fRa"), ("bimba", "ozWa"), ("A", "ozWa"), ("pum", "ka"), ("pum", "ca"), ("pum", "wa"),
    ("puMs", "ka"), ("puMs", "ca"), ("puMs", "wa"), ("sam", "kf"), ("sam", "rAj"), ("ut", "sTAna"), ("zaw", "navati"),
]
_PREFIX_WORDS = [
    ("sam", "kf"), ("ut", "sTA"), ("upa", "eti"), ("parA", "eti"), ("pra", "UQa"), ("pra", "eza"), ("pra", "ayate"), ("parA", "ayate"),
    ("pra", "Ayata"), ("parA", "Ayata"), ("upa", "kf"), ("pari", "kf"), ("tiraH", "kf"), ("namaH", "kf"),
]


@lru_cache(maxsize=None)
def _word_table(context: Context) -> dict[str, list[tuple[str, str, str, bool]]]:
    """The same for joins that word lists decide, and for the ordinary joins of such words."""
    table: dict[str, list] = {k: list(v) for k, v in _table(context).items()}
    words = {"sentence": _SENTENCE_WORDS, "compound": _COMPOUND_WORDS, "prefix": _PREFIX_WORDS + _COMPOUND_WORDS}[context]
    if context != "sentence":
        words = words + list(L.COMPOUND_PAIRS)
        for surface, entries in _table("compound").items():
            table[surface] = list(dict.fromkeys(table.get(surface, []) + entries))
    for a, b in words:
        for flags in _FLAGS:
            for e in all_edits(a, b, context, flags):
                _add(table, a, b, e, context)
    for tail in "aA":                                                # Siva + ehi = Sivehi
        table[""].append((tail, "", "", True))
    return table


@lru_cache(maxsize=1)
def _prefix_stems() -> frozenset[str]:
    """What may stand before the seam when a prefix was joined: upa -> up, sam -> sa."""
    from .prefixes import _chains
    return frozenset(p[: len(p) - n] for p in _chains() for n in (0, 1, 2) if len(p) >= n)

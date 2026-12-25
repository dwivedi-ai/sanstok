"""From pieces of text to sentences, groups and chunks.

A chunk is what stands between spaces. A group is a run of chunks with no pause between them, so that sandhi may cross every
space in it. A sentence is a run of groups: it ends at a danda, a question mark, or a line break, but not between the halves
of a verse, nor before the iti that closes a quotation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

from ..contracts import Token
from ..text import align, detect, normalize, readings
from ..text.sounds import LETTERS, VOWELS

_ENDS = {"।", "॥", "|", "||", "।।", ".", "?", "!"}
_DOUBLE = {"॥", "||", "।।"}
_CLOSERS = set("\"'”’»›)]}")
_HYPHENS = {"-", "‐", "‑", "–"}
_WRAPPED = 50                                                # lines longer than this are taken for prose broken by an editor


@dataclass(slots=True)
class Variant:
    """One way to read a chunk in SLP1. Only text without diacritics has several."""
    slp1: str
    spans: tuple[tuple[int, int], ...]                       # the place of each sound in the whole text
    price: float = 0.0


@dataclass(slots=True)
class Chunk:
    start: int
    end: int
    text: str
    variants: list[Variant]
    kind: str = "word"                                       # word, digit, foreign, parts (joined by hyphens)
    parts: list[Chunk] = field(default_factory=list)


@dataclass(slots=True)
class Block:
    """A sentence before it is read."""
    start: int
    end: int
    groups: list[list[Chunk]]


def blocks(tokens: list[Token], script: str) -> list[Block]:
    lines = _lines(tokens, script)
    out: list[Block] = []
    for n, line in enumerate(lines):
        numbered = out and n and lines[n - 1].mark in _DOUBLE and all(c.kind == "digit" for g in line.groups for c in g)
        if not line.groups or numbered:
            if out and not line.fresh:                       # a verse number, a closing quote
                out[-1].end = line.end
            continue
        before = lines[n - 1] if n else None
        if out and before is not None and _goes_on(before, line, lines[n + 1] if n + 1 < len(lines) else None):
            out[-1].groups += line.groups
            out[-1].end = line.end
        else:
            out.append(Block(line.start, line.end, line.groups))
    return out


@dataclass(slots=True)
class _Line:
    """What stands between two end marks or line breaks."""
    start: int
    end: int
    groups: list[list[Chunk]]
    mark: str = ""                                           # the end mark, "" for a bare line break
    quoted: bool = False                                     # a quotation closed right after the mark
    fresh: bool = True                                       # it begins after a blank line

    @property
    def syllables(self) -> int:
        return sum(c in VOWELS for g in self.groups for chunk in g for v in chunk.variants[:1] for c in v.slp1)

    @property
    def first(self) -> str:
        return self.groups[0][0].variants[0].slp1 if self.groups and self.groups[0][0].variants else ""


def _goes_on(before: _Line, line: _Line, after: _Line | None) -> bool:
    """Whether a sentence continues over the end mark or line break between two lines."""
    if line.fresh:
        return False
    if line.first in ("iti", "ityukte", "ityuktvA", "ityAha") and (before.quoted or before.mark in ("?", "!")):
        return True
    if not before.mark:
        if before.end - before.start > _WRAPPED:
            return True
        return before.syllables >= 8 and before.syllables == line.syllables
    if before.mark in _DOUBLE or line.mark not in _DOUBLE or before.mark in ("?", "!"):
        return False
    return before.syllables >= 14 and abs(before.syllables - line.syllables) <= 1        # the two halves of a verse


def _lines(tokens: list[Token], script: str) -> list[_Line]:
    out: list[_Line] = []
    groups: list[list[Chunk]] = [[]]
    start: int | None = None
    fresh = True
    i = 0

    def close(end: int, mark: str = "", quoted: bool = False) -> None:
        nonlocal groups, start, fresh
        if start is not None:
            out.append(_Line(start, end, [g for g in groups if g], mark, quoted, fresh))
            fresh = False
        groups, start = [[]], None

    end = 0
    while i < len(tokens):
        t = tokens[i]
        if t.kind == "space":
            if "\n" in t.text:
                close(end)
                fresh = fresh or t.text.count("\n") > 1
            i += 1
            continue
        if start is None:
            start = t.start
        end = t.end
        if t.kind == "word":
            j = i
            while j + 2 < len(tokens) and tokens[j + 1].text in _HYPHENS and tokens[j + 2].kind == "word":
                j += 2
            made = chunk(t, script) if j == i else _hyphenated([chunk(x, script) for x in tokens[i : j + 1 : 2]])
            if made.kind == "word":
                groups[-1].append(made)
            else:
                groups += [[made], []]
            end = tokens[j].end
            i = j + 1
            continue
        if t.kind == "digit":
            groups += [[Chunk(t.start, t.end, t.text, [], "digit")], []]
        elif t.kind == "punct" and _is_end(tokens, i, script):
            quoted = False
            while i + 1 < len(tokens) and (tokens[i + 1].text in _CLOSERS or tokens[i + 1].text in _ENDS):
                i += 1
                quoted = quoted or tokens[i].text in _CLOSERS
                end = tokens[i].end
            close(end, t.text, quoted)
        elif groups[-1]:
            groups.append([])
        i += 1
    close(end)
    return out


def _is_end(tokens: list[Token], i: int, script: str) -> bool:
    text = tokens[i].text
    if text[0] in "?!" or text in _ENDS - {"."} or text.startswith(("...", "…")):
        return True
    if text != ".":
        return False
    follows = i + 1 < len(tokens)
    if follows and tokens[i + 1].kind == "word":                # क्रि.श.
        return False
    before = tokens[i - 1] if i else None
    if before is None or before.kind != "word" or not follows:
        return True
    from . import lexicon
    word = chunk(before, script).variants                       # डॉ. राजेन्द्रः: a short piece that is no word is an abbreviation
    return not (word and len(word[0].slp1) <= 5 and lexicon.dictionary_cost(word[0].slp1) is None)


def _hyphenated(parts: list[Chunk]) -> Chunk:
    whole = Chunk(parts[0].start, parts[-1].end, "", [Variant("".join(p.variants[0].slp1 for p in parts if p.variants), ())], "parts", parts)
    return whole if all(p.kind == "word" for p in parts) else Chunk(whole.start, whole.end, "", [], "foreign")


# ------------------------------------------------------------------ one chunk in SLP1

def chunk(token: Token, script: str) -> Chunk:
    own = _script_of(token.text, script)
    if own is None:
        return Chunk(token.start, token.end, token.text, [], "foreign")
    if own == "plain":
        variants = [Variant(slp1, ((token.start, token.end),) * len(slp1), price) for slp1, price in _plain(token.text)]
        return Chunk(token.start, token.end, token.text, variants, "word" if variants else "foreign")
    slp1, spans = _aligned(token.text, own)
    if not slp1 or "?" in slp1 or not any(c in VOWELS or c == "'" for c in slp1) and len(slp1) > 2:
        return Chunk(token.start, token.end, token.text, [], "foreign")
    return Chunk(token.start, token.end, token.text, [Variant(slp1, tuple((a + token.start, b + token.start) for a, b in spans))])


def _script_of(text: str, script: str) -> str | None:
    """The script of one word. A bare English word in a Devanagari text is foreign; one with diacritics is Sanskrit."""
    if any("\u0900" <= c <= "\u097f" for c in text):
        return "devanagari"
    if script != "devanagari":
        return script
    return "iast" if detect(text) == "iast" else None


@lru_cache(maxsize=4_000)
def _aligned(text: str, script: str) -> tuple[str, tuple[tuple[int, int], ...]]:
    made = align(text, script)
    kept = [(c, span) for c, span in zip(made.slp1, made.spans, strict=True) if c in LETTERS or c == "?"]
    slp1 = "".join(c for c, _ in kept)
    return normalize(slp1[:-1]) + slp1[-1:] if slp1[-1:] == "M" else normalize(slp1), tuple(span for _, span in kept)


_WORTH_KEEPING = 4                                           # readings of one plain word that go on to the sentence


@lru_cache(maxsize=1_000)
def _plain(text: str) -> tuple[tuple[str, float], ...]:
    """Readings of a word typed without diacritics: those that are words, else the likeliest strings of letters."""
    from . import lexicon
    listed = [(slp1, 0.12 * rank) for rank, slp1 in enumerate(readings(text, 40))]
    known = []
    for slp1, price in listed:
        shapes = {slp1, slp1[:-1] + "aH" if slp1.endswith("o") else slp1, slp1[:-1] + "H" if slp1[-1] in "rsSz" else slp1}
        costs = [c for shape in shapes if (c := lexicon.dictionary_cost(shape)) is not None]
        if costs:
            known.append((min(costs) + price, slp1, price))
    if known:
        return tuple((slp1, price) for _, slp1, price in sorted(known)[:_WORTH_KEEPING])
    return tuple(listed[:3])

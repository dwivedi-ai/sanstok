"""Taking joined words apart, so that नास्ति in our answer also covers न अस्ति from the learner."""

from __future__ import annotations

from functools import lru_cache

from .. import sandhi, text
from ..text.sounds import VOWELS
from . import words

_SMALL = frozenset("na ca hi tu vA iti eva api aha ha mA me te saH sA asO tat yat kim kaH kA".split())
# What a changed final may have been.
_FINALS = {"o": ("aH",), "r": ("H",), "s": ("H", "n"), "S": ("H", "n"), "z": ("H",), "d": ("t",), "j": ("t",), "c": ("t",), "l": ("t",), "g": ("k",),
           "q": ("w",), "b": ("p",), "n": ("t", "n"), "N": ("k", "m"), "Y": ("m", "n"), "y": ("i", "I", "e"), "v": ("u", "U", "O"), "a": ("aH", "e"),
           "A": ("AH", "E", "O"), "m": ("m",)}


@lru_cache(maxsize=20000)
def known(word: str) -> float:
    """How likely this is a word by itself; 0 when no table has it."""
    return max((r.score for r in words.readings(word)), default=0.0)


@lru_cache(maxsize=8192)
def words_in(joined: str) -> tuple[tuple[str, ...], ...]:
    """The two to four words that sandhi may have joined into this one, the likeliest first. Empty for a plain word."""
    if "'" not in joined and known(joined):
        return ()
    return tuple(w for _, w in _splits(joined, 3)[:6])


def _splits(joined: str, depth: int) -> list[tuple[float, tuple[str, ...]]]:
    found: dict[tuple[str, ...], float] = {}
    for i in range(1, len(joined)):
        for s in sandhi.splits(joined, i, "sentence"):
            plain = not s.rules and not (s.left[-1:] == "m" and s.right[:1] in VOWELS)
            if plain or not _likely(s.left) or not _joins_to(s.left, s.right, joined):
                continue
            if _likely(s.right):
                found[(s.left, s.right)] = max(found.get((s.left, s.right), 0), (known(s.left) + known(s.right)) / 2)
            elif depth > 1:
                for score, rest in _splits(s.right, depth - 1)[:2]:
                    found[(s.left, *rest)] = (known(s.left) + score) / 2 - 0.05
    return sorted(((score, w) for w, score in found.items()), key=lambda x: (len(x[1]), -x[0]))


def _likely(piece: str) -> bool:
    """Rare one-syllable words would explain anything."""
    return known(piece) >= 0.4 and (len(piece) > 3 or piece in _SMALL)


def _joins_to(left: str, right: str, joined: str) -> bool:
    """Some splits are written with a space (sa putraH); one word is no evidence for those."""
    return any(" " not in j.text and text.normalize(j.text) == text.normalize(joined) for j in sandhi.join(left, right))


@lru_cache(maxsize=20000)
def alone(word: str, following: str) -> tuple[str, ...]:
    """The shapes `word` may have by itself, when what we see is its shape before `following`."""
    if not word or not following or word[-1] not in _FINALS:
        return ()
    stem = word[:-1]
    if word.endswith(("Ms", "MS", "Mz")):
        stem = word[:-2]
    out = []
    for final in _FINALS[word[-1]]:
        x = stem + final
        if x == word or not known(x):
            continue
        shown = {j.text.replace(" ", "") for j in sandhi.join(x, following)}
        if (word + following).replace(" ", "") in shown:
            out.append(x)
    return tuple(out)


def apart(units: list[list[str]], beside: frozenset[str] = frozenset()) -> list[list[str]]:
    """The units of one sentence with every joined word taken apart and every final restored, as far as that is clear.

    `beside` holds words of the other answers to the same question; they decide between two ways of splitting.
    """
    flat = [w for u in units for w in u]
    at, out = 0, []
    for unit in units:
        found: list[str] = []
        for w in unit:
            following = flat[at + 1] if at + 1 < len(flat) else ""
            at += 1
            pieces = sorted(words_in(w), key=lambda p: -len(beside & set(p)))
            found += pieces[0] if pieces else [_restored(w, following)]
        out.append(found)
    return out


def _restored(word: str, following: str) -> str:
    if word in ("sa", "eza"):
        return word + "H"
    if word[-1:] not in "aAm" and (word[-1:] == "o" or not known(word) or word[-1:] in "rsSzdjclgqbNYyv"):
        found = alone(word, following)
        if found:
            return found[0]
    return word

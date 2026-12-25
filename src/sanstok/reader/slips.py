"""One slip of the pen away from a word we know: gacCAmI, rAmena, pustakama.

Such a chunk is better left whole, as an unknown word the checker can put right, than cut into short real words that nobody
meant (rAme na). This only prices the two readings against each other. It never says what the writer should have written.
"""

from __future__ import annotations

from collections.abc import Iterator

from . import lexicon

_SLIP = 2.0                                                  # a slip is about as likely as one word in a hundred
_SHORTEST = 4

# Letters that learners exchange (notes 03 and 09, typical errors): length, n and R, the three sibilants, breath, the vowel f.
_SWAPS = {
    "a": ("A",), "A": ("a",), "i": ("I", "f"), "I": ("i",), "u": ("U",), "U": ("u",), "n": ("R",), "R": ("n",),
    "S": ("z", "s"), "z": ("S", "s"), "s": ("S", "z"), "b": ("B", "v"), "v": ("b",), "B": ("b",), "t": ("T", "w"), "T": ("t",),
    "d": ("D", "q"), "D": ("d",), "k": ("K",), "K": ("k",), "g": ("G",), "G": ("g",), "w": ("W", "t"), "W": ("w",), "q": ("Q",),
    "Q": ("q",), "c": ("C", "cC"), "C": ("cC", "c"), "p": ("P",), "P": ("p",), "j": ("J",), "J": ("j",), "e": ("E",), "o": ("O",),
}


def respelled(word: str) -> Iterator[str]:
    """Every string one such slip away."""
    if word[-1] == "a" and word[-2] in "mntd":               # the virama was forgotten
        yield word[:-1]
    if word[-1] == "H":
        yield word[:-1]
    elif word[-1] in "aiu":
        yield word + "H"
    for i, letter in enumerate(word):
        for other in _SWAPS.get(letter, ()):
            yield word[:i] + other + word[i + 1 :]
    at = word.find("ri")
    if at > 0:
        yield word[:at] + "f" + word[at + 2 :]


def slip_cost(word: str) -> float | None:
    """The price of reading the word as a misspelling, or None when no word we know is that near."""
    if not _SHORTEST <= len(word) <= lexicon.LONGEST_WORD:
        return None
    costs = [c for near in respelled(word) if (c := lexicon.free_cost(near, True)) is not None]
    return min(costs) + _SLIP if costs else None

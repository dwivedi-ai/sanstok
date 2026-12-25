"""What happens where a stem meets its ending, inside one word. All SLP1."""

from __future__ import annotations

from dataclasses import dataclass

VOWELS = frozenset("aAiIuUfFxXeEoO")
_GUTTURAL = frozenset("kKgGN")
_LABIAL = frozenset("pPbBm")
_LONG = {"a": "A", "A": "A", "i": "I", "I": "I", "u": "U", "U": "U", "f": "F", "F": "F"}
_GUNA = {"i": "e", "I": "e", "u": "o", "U": "o"}
_VRDDHI = {"e": "E", "E": "E", "o": "O", "O": "O"}
_GLIDE = {"i": "y", "I": "y", "u": "v", "U": "v", "f": "r", "F": "r"}
_BREAK = {"e": "ay", "E": "Ay", "o": "av", "O": "Av"}

_N_TRIGGER = frozenset("fFrz")
_N_LETS_PASS = VOWELS | _GUTTURAL | _LABIAL | frozenset("yvhM")      # 8.4.2
_N_NEEDS_AFTER = VOWELS | frozenset("myvn")
_S_TRIGGER = frozenset("iIuUfFeEoOrkNz")                             # 8.3.57


@dataclass(frozen=True, slots=True)
class Change:
    """One audible step: which rule, and the word before and after it."""
    rule: str
    before: str
    after: str


def syllable_count(text: str) -> int:
    return sum(c in VOWELS for c in text)


def _meet(stem: str, ending: str) -> tuple[str, str, str]:
    """Join; returns (stem part, ending part, rule). The parts are split where the ending starts."""
    if not (stem and ending and stem[-1] in VOWELS and ending[0] in VOWELS):
        return stem, ending, ""
    a, b = stem[-1], ending[0]
    if a in _LONG and _LONG[a] == _LONG.get(b):
        return stem[:-1], _LONG[a] + ending[1:], "6.1.101"
    if a in "aA":
        if b in _GUNA:
            return stem[:-1], _GUNA[b] + ending[1:], "6.1.87"
        return stem[:-1], _VRDDHI[b] + ending[1:], "6.1.88"
    if a in _GLIDE:
        return stem[:-1] + _GLIDE[a], ending, "6.1.77"
    return stem[:-1] + _BREAK[a], ending, "6.1.78"


def _hard_s(stem: str, ending: str) -> str:
    """s of an ending becomes z after i, u, f, e, o, r, k, also across a visarga (8.3.57-59)."""
    if not ending.startswith("s") or len(ending) == 1 or not stem:
        return ending
    before = stem[-2:-1] if stem[-1] == "H" else stem[-1]
    return "z" + ending[1:] if before in _S_TRIGGER else ending


def _n_places(word: str, start: int, head: str, last: str) -> list[tuple[int, bool]]:
    """Places from `start` on where n turns to R, each with True if the change is optional.

    In a compound, `head` is what comes before the last member. A cause that sits only there acts
    optionally (8.4.11), but always when the last member has one syllable (8.4.12) or a guttural (8.4.13)."""
    out = []
    may_stay = syllable_count(last) > 1 and not set(last) & _GUTTURAL
    for i in range(start, len(word) - 1):
        if word[i] != "n" or word[i + 1] not in _N_NEEDS_AFTER or word[i - 1] == "G":     # vftraGnA (8.4.22)
            continue
        for k in range(i - 1, -1, -1):
            c = word[k]
            if c in _N_TRIGGER:
                out.append((i, k < len(head) and may_stay))
                break
            if c not in _N_LETS_PASS:
                break
    return out


def hard_n(word: str, start: int = 0) -> str:
    """The word with every n from `start` on changed to R where it must or may be."""
    chars = list(word)
    for i, _ in _n_places(word, start, "", ""):
        chars[i] = "R"
    return "".join(chars)


def pause(word: str) -> str:
    return word[:-1] + "H" if word and word[-1] in "sr" else word


def finish(stem: str, ending: str, head: str = "", last: str = "", own_n: bool = False) -> tuple[list[str], list[Change]]:
    """The finished word or words (usual first) and the audible steps that led to the first.

    head, last: the members of a compound, as in the dictionary (see `_n_places`).
    own_n: a final n belongs to the word itself (BAnu: BAn+O), so it never changes; the n of karman does."""
    changes: list[Change] = []

    def note(rule: str, before: str, after: str) -> str:
        if after != before:
            changes.append(Change(rule, before, after))
        return after

    left, right, rule = _meet(stem, ending)
    word = left + right
    if rule:
        changes.append(Change(rule, f"{stem} + {ending}", word))
    hard = _hard_s(left, right)
    word = note("8.3.59", word, left + hard)
    start = len(left) - 1 if stem.endswith("n") and not own_n else len(left)
    places = _n_places(word, start, head, last)
    plain = word
    word = note("8.4.2", word, hard_n(word, start))
    words = [pause(word)]
    if places and all(free for _, free in places):
        words.append(pause(plain))
    if word and word[-1] in "sr":
        note("8.3.15", word, words[0])
    return words, changes

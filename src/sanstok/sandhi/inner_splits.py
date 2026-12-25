"""The inverse of `join_inside`: which stem and ending could have made this word, with the seam at `i`."""

from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache

from ..text.sounds import CONSONANTS, LETTERS, VOWELS
from .inner import PADA_ENDINGS, _first_change, _seams, join_inside
from .edges import with_plain_n
from .pausal import H_TO_K, H_TO_T, J_TO_W
from .shapes import Split

_UNBREATHE = {"B": "b", "D": "d", "G": "g", "Q": "q"}
_ENDINGS = (
    *VOWELS, "am", "as", "aH", *PADA_ENDINGS, "sya", "si", "se", "sta", "ya", "yati", "ra", "va", "la", "ma", "na", "nna", "ta", "tva", "Ta",
    "Da", "Dva", "da", "ka", "Ca", "ha",
)


def split_inside(word: str, i: int) -> Iterator[Split]:
    seen = set()
    for size in range(min(len(word) - i, _longest()) + 1):
        for tail, head, rules in _seam_table().get(word[i : i + size], ()):
            for left in _stems(word[:i], tail):
                for right in _endings(head, word[i + size :]):
                    if (left, right) in seen or not right or right[0] not in LETTERS or not any(c in VOWELS for c in left) or left[-1] not in LETTERS:
                        continue
                    seen.add((left, right))
                    hit = next((j for j in join_inside(left, right) if j.text == word and j.at == i), None)
                    if hit:
                        yield Split(left, right, hit.rules or rules, ("inside",), i, i + size)


def _stems(before: str, tail: str) -> list[str]:
    """The stem as it stands, and with a breath given back: Bot(sya) from boD."""
    out = [before + tail]
    for k in range(len(before) - 1, max(len(before) - 5, -1), -1):
        if before[k] in _UNBREATHE:
            out.append(before[:k] + _UNBREATHE[before[k]] + before[k + 1 :] + tail)
            break
    if before.endswith("Q"):
        out.append(before[:-1] + "q" + tail)
    return out


def _endings(head: str, after: str) -> list[str]:
    """The ending before the stem turned its s to z, or an n to R."""
    whole = head + after
    out = [whole]
    if whole[:1] == "z":
        out.append("s" + {"w": "t", "W": "T", "R": "n"}.get(whole[1:2], whole[1:2]) + whole[2:])
    for base in tuple(out):
        out += with_plain_n(base)
    return out


@lru_cache(maxsize=1)
def _longest() -> int:
    return max(map(len, _seam_table()))


@lru_cache(maxsize=1)
def _seam_table() -> dict[str, list[tuple[str, str, tuple[str, ...]]]]:
    """Text of the seam -> (end of the stem, start of the ending), from joining sample stems and endings."""
    table: dict[str, dict] = {}
    for stem in _sample_stems():
        for ending in _ENDINGS:
            for new_stem, new_end, at, rules in _seams(stem, ending):
                at = min(at, _first_change(stem, new_stem + new_end))
                same = 0
                while same < min(len(ending), len(new_end)) and ending[-1 - same] == new_end[-1 - same]:
                    same += 1
                head = ending[: len(ending) - same]
                mid = new_stem[at:] + new_end[: len(new_end) - same]
                table.setdefault(mid, {}).setdefault((stem[at:], head), rules)
    for text, tail in (("z", "s"), ("R", "n"), ("R", "m"), ("Ms", "ns"), ("Ms", "ms"), ("Mz", "ns")):      # changed by the finished word, not the seam
        table.setdefault(text, {}).setdefault((tail, ""), ())
    return {k: [(t, h, r) for (t, h), r in v.items()] for k, v in table.items()}


@lru_cache(maxsize=1)
def _sample_stems() -> tuple[str, ...]:
    bare = [v + c for v in "aAiIuUfeEoO" for c in CONSONANTS + "H"]
    clusters = [v + n for v in "aiufAIU" for n in ("NK", "Nk", "Ng", "NG", "Yc", "Yj", "YC", "nt", "nT", "nd", "nD", "mp", "mP", "mb", "mB", "Ms", "ns", "ms",
                                                   "Mh", "RW", "Rq", "Rw", "kz", "Sc", "jj", "sj", "cC", "rj", "rc", "rD", "rB", "rh", "rz", "rS",
                                                   "zp", "zk", "sk", "lg", "kt", "rk", "rg", "rt", "rd", "rp", "rs")]
    roots = [*J_TO_W, *H_TO_K, *H_TO_T, "vah", "sah", "daD", "DaD", "ahan", "sraj", "marj", "Barj", "vraSc", "tyaj", "druh", "droh", "muh", "moh", "doh", "deh",
             "diS", "dfS", "spfS", "daDfz", "vidvas", "lih", "leh", "roh", "guh", "goh"]
    return tuple([k + v for v in VOWELS for k in ("k", "tak")] + ["Sakn" + v for v in "uU"] + bare + clusters + roots)

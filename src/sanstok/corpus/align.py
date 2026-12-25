"""Compares the word forms DCS lists with the letters printed in its text line.

DCS gives every word a form without sandhi, but for most words a program wrote it (UnsandhiedReconstructed=True),
and that program makes mistakes: bhārataiḥ for the vocative bhārata, bhagavant for bhagavān, te where the text
has tava, tattvāt for tattvataḥ. So a form counts as seen only when it can really have produced the printed letters. The rules here are looser
than grammar on purpose: they decide whether two spellings can be the same word, not whether a join is correct.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

VOWELS = frozenset("aAiIuUfFxXeEoO")
_VOICED = frozenset("gGNjJYqQRdDnbBmyrlLvh")
_RETROFLEX = str.maketrans("Rz", "ns")            # n and s turn retroflex across the join: pra + namati
_NASAL = re.compile(r"[NYnmM](?=[kKgGcCjJwWqQtTdDpPbB])")       # saMdhi and sandhi are one word
_DENTAL, _GUTTURAL, _RETRO = "tdncjlwqY", "kgN", "wqR"
_STOPS = {
    "k": _GUTTURAL, "g": _GUTTURAL, "w": _RETRO, "q": _RETRO, "p": "pbm", "b": "pbm", "t": _DENTAL, "d": _DENTAL,
    "D": _DENTAL, "c": _GUTTURAL, "j": _GUTTURAL + _RETRO, "S": _GUTTURAL + _RETRO, "z": _RETRO + "k",
    "h": _GUTTURAL + _RETRO + "td", "B": "pbm",
}
_ASPIRATE = {"g": "G", "j": "J", "q": "Q", "d": "D", "b": "B"}
_MERGE = {
    ("a", "a"): "A", ("a", "i"): "e", ("a", "u"): "o", ("a", "f"): "ar", ("a", "e"): "E", ("a", "E"): "E",
    ("a", "o"): "O", ("a", "O"): "O", ("i", "i"): "I", ("u", "u"): "U", ("f", "f"): "F", ("a", "x"): "al",
}
_SHORT = {"A": "a", "I": "i", "U": "u", "F": "f"}
_LONG = {"a": "A", "i": "I", "u": "U", "f": "F"}
_GLIDE = {"i": "y", "u": "v", "f": "r"}
_BREAK = {"e": ("ay", "a"), "o": ("av", "a"), "E": ("Ay", "A"), "O": ("Av", "A")}


def fold(text: str) -> str:
    """Letters that differ only by a spelling habit or a retroflex rule become the same. Keeps the length."""
    return _NASAL.sub("M", text.translate(_RETROFLEX))


def pausa(form: str) -> str:
    """The form as it stands alone: tatas and punar end in visarga, yad in t."""
    if form[-1:] in ("s", "r"):
        return form[:-1] + "H"
    return form[:-1] + "t" if form[-1:] == "d" else form


@lru_cache(maxsize=200_000)
def joins(end: str, start: str) -> tuple[tuple[int, str, int], ...]:
    """Ways a word ending in `end` can meet one beginning with `start`: letters lost, letters written, letters lost.

    `end` is the last two letters of the first word and `start` the first two of the second ("" at a line end).
    """
    last, first = end[-1:], start[:1]
    out: list[tuple[int, str, int]] = [(0, "", 0)]
    if last in VOWELS:
        out += _after_vowel(last, first)
    elif last in "Hsr":
        out += _after_visarga(end[:-1][-1:], first)
    elif last == "m" or last == "M":
        out += [(1, nasal, 0) for nasal in "MNYRnm"]
    elif last == "n":
        out += [(1, x, 0) for x in ("nn", "Ms", "MS", "Mz", "Y", "R", "M", "Ml", "l", "~l", "Yc")]
        if first == "S":
            out += [(1, x, 1) for x in ("YC", "YcC", "nC")]
    elif last in _STOPS:
        out += [(1, x, 0) for x in _STOPS[last]]
        if first == "S" and last in "td":
            out.append((1, "cC", 1))
        if first == "h":
            out += [(1, x + _ASPIRATE[x], 1) for x in _STOPS[last] if x in _ASPIRATE]
        if first in ("s", "z") and last in "td":
            out.append((1, "t", 1))
    elif last == "N":
        out.append((1, "NN", 0))
    if first == "C":
        out += [(cut, mid + "c", 0) for cut, mid, lost in tuple(out) if lost == 0]
    return tuple(dict.fromkeys(out))


def _after_vowel(last: str, first: str) -> list[tuple[int, str, int]]:
    if first not in VOWELS or not first:
        return []
    short, other = _SHORT.get(last, last), _SHORT.get(first, first)
    out = []
    if (short, other) in _MERGE:
        out.append((1, _MERGE[short, other], 1))
    if short == "a" and other == "f":
        out += [(1, "Ar", 1), (1, "a", 0)]
    if short == "a" and first in "eo":
        out.append((1, "", 0))                    # preta + eti, and the pararūpa of 6.1.94
    if short in _GLIDE and short != other:
        out.append((1, _GLIDE[short], 0))
    if last in _BREAK:
        out += [(1, x, 0) for x in _BREAK[last]]
    if last in "eo" and first == "a":
        out += [(0, "'", 1), (0, "", 1)]
    return out


def _after_visarga(before: str, first: str) -> list[tuple[int, str, int]]:
    out = [(1, x, 0) for x in "HrSzs"]
    if before == "a":
        out += [(2, "o", 0), (1, "", 0)]
        if first == "a":
            out += [(2, "o'", 1), (2, "o", 1)]
        elif first in VOWELS and first:
            out += [(cut + 1, mid, lost) for cut, mid, lost in _after_vowel("a", first)]     # sa eva, seva
    elif before == "A":
        out.append((1, "", 0))
        if first in VOWELS and first:
            out += [(cut + 1, mid, lost) for cut, mid, lost in _after_vowel("A", first)]
    if first in ("s", "S", "z"):
        out.append((1, "", 0))
    if first == "r" and before in _LONG:
        out.append((2, _LONG[before], 0))
    if first == "r" and before in _SHORT:
        out.append((1, "", 0))
    return out


@dataclass(frozen=True, slots=True)
class Fit:
    """Which of the offered forms gave the printed letters, and where each one stands."""
    forms: list[str]
    spans: list[tuple[int, int]]


def fit(chunk: str, choices: list[list[str]]) -> Fit | None:
    """Finds one form per word, taken from the choices offered for it, that together give a run of printed letters.

    The last form may show the sandhi it has with the next word. Two words that melt into one letter share it.
    """
    line = fold(chunk)
    words = [[(form, fold(form)) for form in dict.fromkeys(offered)] for offered in choices]
    found: list[tuple[str, int, int]] = []

    def walk(i: int, at: int, skips: dict[int, int]) -> bool:
        """Word i begins at `at` in the line; `skips` says how many of its letters are already used up, by form."""
        for n, (form, word) in enumerate(words[i]):
            skip = skips.get(n, skips.get(-1, 0))
            if i == len(words) - 1:
                for cut, mid, _ in _line_end(word[-2:]):
                    if cut <= len(word) - skip and line[at:] == word[skip:len(word) - cut] + mid:
                        found.append((form, at - (i > 0 and skip > 0), len(line)))
                        return True
                continue
            starts = {}
            for m, (_, follower) in enumerate(words[i + 1]):
                for cut, mid, lost in joins(word[-2:], follower[:2]):
                    if cut <= len(word) - skip:
                        body = word[skip:len(word) - cut] + mid
                        if line.startswith(body, at):
                            starts.setdefault(at + len(body), {}).setdefault(m, set()).add(lost)
            for after, by_form in starts.items():
                for lost in {x for losts in by_form.values() for x in losts}:
                    allowed = {m: lost if lost in losts else 99 for m, losts in by_form.items()}
                    if walk(i + 1, after, {-1: 99} | allowed):
                        found.append((form, at - (i > 0 and skip > 0), after))
                        return True
        return False

    if not words or not walk(0, *_start(line, words[0])):
        return None
    found.reverse()
    return Fit([form for form, _, _ in found], [(start, end) for _, start, end in found])


def _start(line: str, words: list[tuple[str, str]]) -> tuple[int, dict[int, int]]:
    places = [_first_letter(line, word) for _, word in words]
    at = max(place for place, _ in places)
    return at, {n: skip if place == at else 99 for n, (place, skip) in enumerate(places)}


def _first_letter(line: str, word: str) -> tuple[int, int]:
    """What the word before may have done to the first letter."""
    if word[:1] == "a" and line[:1] == "'":
        return 1, 1
    pair = line[:1] + word[:1]
    if pair in ("CS", "Gh", "Jh", "Qh", "Dh", "Bh", "wt", "WT") and line[:1] != word[:1]:
        return 1, 1
    if word[:1] == "a" and line[:1] != "a":
        return 0, 1                               # avagraha not written: so 'pi as so pi
    return 0, 0


@lru_cache(maxsize=100_000)
def _line_end(end: str) -> tuple[tuple[int, str, int], ...]:
    """Every shape the end of a word can take when we do not look at what follows."""
    out: dict[tuple[int, str, int], None] = {}
    for start in ("", "a", "A", "i", "u", "f", "e", "o", "k", "c", "w", "t", "S", "s", "r", "g", "j", "n", "C", "h"):
        for cut, mid, lost in joins(end, start):
            if lost == 0:
                out[cut, mid, 0] = None
    out[0, "", 0] = None
    return tuple(out)


_BACK = (                                         # printed ending, endings it can come from, commonest first
    ("Ms", ("n",)), ("MS", ("n",)), ("Mz", ("n",)), ("nn", ("n",)), ("NN", ("N",)),
    ("ay", ("e",)), ("Ay", ("E",)), ("av", ("o",)), ("Av", ("O",)),
    ("M", ("m",)), ("o", ("aH", "o")), ("a", ("a", "aH", "e", "o")), ("A", ("A", "AH", "aH", "E", "O")),
    ("I", ("I", "iH", "IH")), ("U", ("U", "uH", "UH")),
    ("r", ("H",)), ("S", ("H",)), ("z", ("H",)), ("s", ("H",)), ("y", ("i", "I")), ("v", ("u", "U")),
    ("d", ("t",)), ("c", ("t",)), ("j", ("t",)), ("l", ("t", "n")), ("n", ("n", "t", "m")), ("Y", ("n", "m", "t")),
    ("g", ("k",)), ("q", ("w", "t")), ("w", ("w", "t")), ("b", ("p",)), ("N", ("N", "k", "m")), ("R", ("n", "w", "m")),
    ("m", ("m", "p")),
)


def undo(printed: str, listed: str) -> str:
    """The free-standing form of a printed word, using the form DCS lists only to choose between endings."""
    word = _undo_start(printed, listed)
    goal = pausa(listed)
    for ending, sources in _BACK:
        if word.endswith(ending):
            stem = word[:-len(ending)]
            return max((stem + s for s in sources), key=lambda w: (w == goal, _common_end(w, goal) > 1))
    return word


def _undo_start(printed: str, listed: str) -> str:
    first, wanted = printed[:1], listed[:1]
    if first == "'":
        return "a" + printed[1:]
    if first + wanted in ("CS", "Gh", "Jh", "Qh", "Dh", "Bh", "zs", "wt", "Rn"):
        return wanted + printed[1:]
    if printed.startswith("cC"):
        return printed[1:]
    if wanted == "a" and first != "a" and listed[1:3] == printed[:2]:
        return "a" + printed
    return printed


def _common_end(a: str, b: str) -> int:
    n = 0
    while n < min(len(a), len(b)) and a[-1 - n] == b[-1 - n]:
        n += 1
    return n


_PRONOUNS = (
    ("me", "mama", "mahyam"), ("te", "tava", "tuByam"), ("mA", "mAm"), ("tvA", "tvAm"),
    ("naH", "asmAkam", "asmAn", "asmaByam"), ("vaH", "yuzmAkam", "yuzmAn", "yuzmaByam"),
    ("nO", "AvayoH", "AvAm", "AvAByAm"), ("vAm", "yuvayoH", "yuvAm", "yuvAByAm"),
)
_FULL_AND_SHORT = {form: group for group in _PRONOUNS for form in group}


def choices(listed: str, lemma: str, tag: str) -> list[str]:
    """The form DCS lists, after the forms it should have listed where its generator is known to fail."""
    out: list[str] = []
    singular = "Number=Sing" in tag
    if "Case=Voc" in tag and singular and (lemma.endswith("a") and "Gender=Fem" not in tag or lemma.endswith("an")):
        out.append(lemma)
    if lemma.endswith("ant"):
        if "Case=Nom" in tag and singular and "Gender=Masc" in tag:
            out.append(lemma[:-3] + "An")
        elif listed.startswith(lemma):
            out.append(lemma[:-3] + "at" + listed[len(lemma):])
    if lemma.endswith(("vas", "yas")) and listed.endswith("AH") and "Case=Nom" in tag and singular:
        out.append(listed[:-1] + "n")
    if listed.endswith("tavan") and "Case=Nom" in tag:
        out.append(listed[:-2] + "An")
    out.append(listed)
    if listed.endswith("z"):
        out.append(listed[:-1] + "w")
    out += _FULL_AND_SHORT.get(listed, ())
    out += _other_spellings(listed, tag)
    return out


def _other_spellings(listed: str, tag: str) -> list[str]:
    out = []
    if "Case=Abl" in tag and (stem := _stem_before_tas(listed)):
        out.append(stem + "taH")
    if "Gender=Fem" in tag:
        out += [listed.replace(a, b) for a, b in (("atI", "antI"), ("antI", "atI"), ("aty", "anty")) if a in listed]
        if listed[-1:] == "A" and "Case=Nom" in tag:
            out.append(listed[:-1] + "I")
    if listed.endswith("eBiH"):
        out.append(listed[:-4] + "EH")
    if listed.endswith("Yc"):
        out.append(listed[:-2] + "k")
    for double in ("tt", "dD", "cC", "mm", "yy", "RR", "kk", "jj", "vv"):
        if double in listed:
            out.append(listed.replace(double, double[1]))
    out += [listed.replace("r" + x, "r" + y + x) for x, y in ("tt", "yy", "mm", "vv", "Dd", "RR", "jj", "Tt")
            if "r" + x in listed]
    return out


def _stem_before_tas(listed: str) -> str:
    """The stem that takes -tas: tattva from tattvAt, Bakti from BaktyAH."""
    if listed.endswith("At"):
        return listed[:-2] + "a"
    if listed.endswith("yAH"):
        return listed[:-3] + "i"
    return listed[:-2] + "i" if listed.endswith("eH") else ""

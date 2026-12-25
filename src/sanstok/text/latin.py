"""Ordinary Latin typing: which scheme is it, and what could a word without diacritics mean?"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from . import likelihood, scripts
from .sounds import normalize

SCHEMES = ("slp1", "hk", "itrans", "velthuis", "wx")        # on a tie the earlier one is named

_ROMAN_MARKS = set("āīūēōṛṝḷḹṃṁḥẖḫṅñṭḍṇśṣḻçïü")
_CODES = re.compile(r"R\^|L\^|~[nNm]|N\^|\.[a-zN](?=[a-zA-Z.\"~])|\.[mhn](?![a-zA-Z])|\"[ns]|(?<=[a-zA-Z])[A-Z]")
_TELLTALE = re.compile(r"[fxqzw]")                          # lower-case letters that ordinary typing seldom uses
_WORD = re.compile(r"[A-Za-z.~^\"'_]*[A-Za-z][A-Za-z.~^\"'_]*")
_GIBBERISH = 75                                             # cost per sound above which no scheme fits
_CLEARLY = 40                                               # how much better a scheme must be than plain reading


def _letters(text: str) -> tuple[int, int]:
    devanagari = sum("\u0900" <= c <= "\u097f" and c.isalpha() for c in text)
    latin = sum(c.isalpha() and "LATIN" in unicodedata.name(c, "") for c in text)
    return devanagari, latin


def detect(text: str) -> str:
    """Name the script or scheme; `plain` when Latin letters do not say which sounds are meant."""
    devanagari, latin = _letters(text)
    if devanagari:
        return "devanagari" if devanagari * 2 >= latin else _detect_latin(text)
    return _detect_latin(text) if latin else ("devanagari" if re.search("[०-९।॥ऽ]", text) else "plain")


def _detect_latin(text: str) -> str:
    composed = unicodedata.normalize("NFC", text).lower()
    if any(c in _ROMAN_MARKS or unicodedata.combining(c) for c in composed):
        return "iast"
    words = _WORD.findall(text)[:60]
    if not words or "".join(words).isupper() and len("".join(words)) > 3:
        return "plain"
    marked = any(_CODES.search(w) for w in words)
    if not marked and not any(_TELLTALE.search(w) or w[0].isupper() for w in words):
        return "plain"
    costs = {scheme: sum(_cost(w, scheme) for w in words) for scheme in SCHEMES}
    best = min(SCHEMES, key=lambda s: costs[s])
    if costs[best] > (_GIBBERISH if marked else _GIBBERISH - 27) * sum(len(w) for w in words):
        return "plain"
    if not marked and costs[best] + _CLEARLY > sum(_plain_cost(w) for w in words):
        return "plain"
    return best


def _cost(word: str, scheme: str) -> int:
    sounds = scripts.read(word.strip("."), scheme)[0]
    return sum(likelihood.cost(part) for part in re.split(r"[^A-Za-z~]+", sounds) if part) + 200 * sum(not c.isalpha() and c not in "~'" for c in sounds)


def _plain_cost(word: str) -> int:
    ranked = _ranked(word.lower())
    return ranked[0][0] if ranked else 0                    # not Sanskrit in any spelling: leave it alone


# ------------------------------------------------------------------ readings of plain typing
# Each typed group: the sounds it may stand for, with a price for the less usual ones.

_GROUPS: dict[str, tuple[tuple[str, int], ...]] = {
    "a": (("a", 0), ("A", 10)), "aa": (("A", 0),), "i": (("i", 0), ("I", 5)), "ii": (("I", 0),), "ee": (("I", 0), ("e", 40)),
    "u": (("u", 0), ("U", 10)), "uu": (("U", 0),), "oo": (("U", 0), ("o", 40)), "e": (("e", 0), ("E", 50)),
    "ai": (("E", 0),), "o": (("o", 0), ("O", 50)), "au": (("O", 0),), "ou": (("O", 0),), "ei": (("E", 20), ("e", 20)),
    "ri": (("f", 0), ("ri", 0), ("rI", 5)), "ru": (("ru", 0), ("rU", 8), ("f", 30)), "rr": (("rr", 0), ("F", 20)),
    "k": (("k", 0),), "kh": (("K", 0),), "g": (("g", 0),), "gh": (("G", 0),), "q": (("k", 0),),
    "ng": (("Ng", 0), ("N", 60)), "c": (("c", 0), ("k", 40)), "ch": (("c", 0), ("C", 15), ("cC", 35)), "chh": (("C", 0), ("cC", 5)),
    "cch": (("cC", 0), ("cc", 5)), "chch": (("cc", 0), ("cC", 10)), "chchh": (("cC", 0),), "cchh": (("cC", 0),),
    "j": (("j", 0),), "jh": (("J", 0),), "jn": (("jY", 0),), "gy": (("jY", 0), ("gy", 10)), "gn": (("gn", 0), ("jY", 40)),
    "dny": (("jY", 0),), "jny": (("jY", 0),),
    "t": (("t", 0), ("w", 10)), "th": (("T", 0), ("W", 10), ("t", 50)), "d": (("d", 0), ("q", 10)), "dh": (("D", 0), ("Q", 10)),
    "tth": (("tT", 0), ("wW", 0)), "tv": (("tv", 0), ("ttv", 20)), "tw": (("tv", 0), ("ttv", 20)),
    "n": (("n", 0), ("R", 10), ("M", 10), ("N", 10), ("Y", 10)), "m": (("m", 0), ("M", 5)),
    "p": (("p", 0),), "ph": (("P", 0),), "f": (("P", 10),), "b": (("b", 0), ("v", 50)), "bh": (("B", 0),),
    "y": (("y", 0),), "r": (("r", 0), ("f", 5)), "l": (("l", 0), ("x", 60)), "v": (("v", 0),), "w": (("v", 0),),
    "s": (("s", 0), ("S", 18), ("z", 25)), "sh": (("S", 0), ("z", 0)), "ss": (("ss", 0), ("Hs", 20), ("Ss", 40)),
    "h": (("h", 0), ("H", 0)), "x": (("kz", 0),), "z": (("z", 0), ("S", 10), ("j", 20)), "'": (("'", 0),),
}
_LONGEST_GROUP = max(map(len, _GROUPS))
_BEAM = 120
_BARE_END = {"m": 0, "n": 4, "t": 8} | dict.fromkeys("kwp", 15) | dict.fromkeys("rsSzcjdDhqQRNYl", 25)   # yog: yoga before yog
_BEFORE = {"N": "kKgG", "Y": "cCjJaAiIuUeEoOf", "R": "wWqQRaAiIuUfeEoOymv", "M": "SzshyrlvkKgGcCjJwWqQtTdDpPbBnm"}
_VOWEL = tuple("aAiIuUfFxeEoO")


def _fits(sounds: str, added: str) -> bool:
    """Nasals agree with what follows; visarga and anusvara need a vowel before them; r-vowels stand between consonants."""
    last, first = sounds[-1:], added[0]
    if last in _BEFORE and last and first not in _BEFORE[last]:
        return False
    if last == "H" and first not in "kKpPSzscCtT":
        return False
    if first in "MH" and last not in _VOWEL:
        return False
    if last in ("c", "j") and first in "nRm" or last in tuple("zwqWQ") and first in "tTdDn":
        return False
    if last == "n" and first in "kKgGcCjJwWqQpPbBSzsh":
        return False
    if last == "m" and first in "kKgGcCjJwWqQtTdDSzs":
        return False
    if last in _VOWEL and first in _VOWEL:
        return False
    return not (first == "f" and last and last in "rfF")


@lru_cache(maxsize=4096)
def _ranked(word: str) -> tuple[tuple[int, str], ...]:
    beams: list[dict[str, int]] = [{} for _ in range(len(word) + 1)]
    beams[0][""] = 0
    for i in range(len(word)):
        kept = sorted(beams[i].items(), key=lambda item: item[1])[:_BEAM]
        for size in range(1, min(_LONGEST_GROUP, len(word) - i) + 1):
            options = _GROUPS.get(word[i : i + size])
            if not options:
                continue
            target = beams[i + size]
            for sounds, paid in kept:
                for added, price in options:
                    if not _fits(sounds, added):
                        continue
                    total, text = paid + price, sounds
                    for c in added:
                        total += likelihood.step((likelihood.START + text)[-2:], c)
                        text += c
                    if total < target.get(text, 10**9):
                        target[text] = total
    ends: dict[str, int] = {}
    for sounds, total in beams[-1].items():
        last = sounds[-1:]
        if last in _VOWEL or last in ("M", "H"):
            ends[sounds] = total
            continue
        if last in _BARE_END and sounds[-2:-1] in (*_VOWEL, "k", "r"):
            ends[sounds] = total + _BARE_END[last] + 15 * (sounds[-2] == "f")        # sanskrit is saMskfta
        ends[sounds + "a"] = total + likelihood.step((likelihood.START + sounds)[-2:], "a")
    return tuple(sorted((total, sounds) for sounds, total in ends.items()))


def readings(latin: str, limit: int = 40) -> list[str]:
    """What a word typed without diacritics may be, in SLP1, best guess first, at most `limit`.

    namaste -> namaste; sanskrit -> saMskfta. A final a is supplied where Hindi and English drop it
    (yog -> yoga). Capitals are also tried as SLP1, Harvard-Kyoto and ITRANS. The guesses are only
    likely letter strings: look them up before showing them. Several words are read one by one. Nasals are written as
    `normalize` writes them (saNgIta, aham), so one word does not take up two places.
    """
    words = latin.split()
    if not words:
        return []
    if len(words) > 1:
        lists = [readings(w, max(3, limit)) for w in words]
        best = " ".join(options[0] for options in lists if options)
        swapped = [
            " ".join(alternative if k == j else options[0] for k, options in enumerate(lists) if options)
            for rank in range(1, limit) for j, choice in enumerate(lists) if rank < len(choice) for alternative in (choice[rank],)
        ]
        return list(dict.fromkeys([best, *swapped]))[:limit]
    word = "".join(c for c in unicodedata.normalize("NFD", words[0].replace("’", "'")) if not unicodedata.combining(c)).strip(".,;:!?\"()'")
    letters = re.sub(r"[^a-z']", "", word.lower())
    if not letters:
        return []
    ranked = list(_ranked(letters))
    if word != word.lower():
        for scheme in SCHEMES:
            sounds = scripts.read(word, scheme)[0]
            if sounds.isalpha():
                ranked.append((likelihood.cost(sounds) - 10, sounds))
        ranked.sort()
    return list(dict.fromkeys(normalize(sounds) for _, sounds in ranked))[:limit]

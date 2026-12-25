"""The Sanskrit in the cards and frames, checked with tools that did not produce it.

"a + b = c" examples go through `sanstok.sandhi.join`; words of composed examples are looked up in Vidyut's word list
(Kosha). Not checked: whether a composed sentence as a whole is idiomatic, and sentences quoted from a grammar.
"""

from __future__ import annotations

import re
from functools import lru_cache

import pytest
from rule_files import CARDS, FRAMES, ROOT
from vidyut.kosha import Kosha
from vidyut.lipi import Scheme, transliterate

from sanstok.sandhi import join

_ENDINGS = {"H": "sr", "M": "m", "g": "k", "d": "t", "b": "p", "q": "w", "t": "d", "p": "b", "k": "gcjS", "w": "qcjSzh", "r": "s"}
_FLAGS = ("", "r_final", "dual", "particle")

# Words the list lacks, each formed by a rule its card explains.
NOT_IN_KOSHA = {
    "bAlikA", "bAlikAH", "yaTASakti", "landananagare", "sArDanavavAdane", "rAmaSca",       # -ikA, compounds, joined writing
}


def slp1(text: str) -> str:
    return transliterate(text, Scheme.Devanagari, Scheme.Slp1)


@lru_cache(maxsize=1)
def kosha() -> Kosha:
    return Kosha(ROOT / "data" / "vidyut" / "kosha")


def known(word: str) -> bool:
    return any(w in kosha() for w in [word, *(word[:-1] + c for c in _ENDINGS.get(word[-1], ""))])


def joins(parts: list[str]) -> set[str]:
    results = set()
    for context in ("sentence", "compound", "prefix", "inside"):
        texts = {parts[0]}
        for part in parts[1:]:
            texts = {j.text for t in texts for flag in _FLAGS
                     for j in join(t, part, context=context, a_flags=frozenset([flag] if flag else []))}
        results |= texts
    return {re.sub("[ ']", "", t) for t in results}


ALL = [(item["id"], kind, e) for _, item in [*CARDS, *FRAMES] for kind in ("examples", "wrong") for e in item.get(kind, [])]
SUMS = [(i, slp1(e["sa"])) for i, kind, e in ALL if kind == "examples" and "+" in e["sa"] and "=" in e["sa"]]
OWN = [(i, slp1(e["sa"])) for i, kind, e in ALL if kind == "examples" and e.get("composed") and "=" not in e["sa"]]


@pytest.mark.parametrize(("card", "text"), SUMS, ids=[f"{i}-{t}" for i, t in SUMS])
def test_sum(card: str, text: str) -> None:
    left, right = text.split("=")
    result = re.sub("[ ']", "", right)
    assert result in joins([p.strip() for p in left.split("+")]) or known(result)      # known: vowel grades inside a word


@pytest.mark.parametrize(("card", "text"), OWN, ids=[f"{i}-{t}" for i, t in OWN])
def test_composed_words_exist(card: str, text: str) -> None:
    words = [w for w in re.findall("[A-Za-z']+", text) if "'" not in w and w not in NOT_IN_KOSHA]
    assert [w for w in words if not known(w) and not (w.endswith("o") and known(w[:-1] + "aH"))] == []

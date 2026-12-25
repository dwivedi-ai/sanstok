"""DCS spelling (IAST, with a few damaged letters) to SLP1.

DCS writes both the vowel in kḷpta and the Vedic consonant in agnim īḷe as ḷ, and the release of
August 2026 has the halfwidth Hangul letters U+FFB1 and U+FFB2 where ḷ and ḹ stood.
"""

from __future__ import annotations

import re

_PAIRS = {
    "kh": "K", "gh": "G", "ch": "C", "jh": "J", "ṭh": "W", "ḍh": "Q", "th": "T", "dh": "D", "ph": "P", "bh": "B",
    "ai": "E", "au": "O",
}
_SINGLE = str.maketrans({
    "ā": "A", "ī": "I", "ū": "U", "ṛ": "f", "ṝ": "F", "ḹ": "X", "ṃ": "M", "ṁ": "M", "ḥ": "H",
    "ṅ": "N", "ñ": "Y", "ṭ": "w", "ḍ": "q", "ṇ": "R", "ś": "S", "ṣ": "z",
})
_PAIR = re.compile("|".join(_PAIRS))
_CONSONANT_L = re.compile(r"(?<=[aAiIuUfFeEoO])ḷ")
_REPAIR = str.maketrans({"\uffb1": "ḷ", "\uffb2": "ḹ"})


def to_slp1(iast: str) -> str:
    text = _PAIR.sub(lambda m: _PAIRS[m[0]], iast.translate(_REPAIR)).translate(_SINGLE)
    return _CONSONANT_L.sub("L", text).replace("ḷ", "x")

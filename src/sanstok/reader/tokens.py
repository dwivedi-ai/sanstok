"""Cutting a text into pieces without losing a character.

The pieces are found in the repaired text (`text.clean`: a colon typed for visarga belongs to its word), but their
borders are places in the text as typed. The borders never go backwards, so the pieces always join up again.
"""

from __future__ import annotations

import re
from functools import lru_cache

from ..contracts import Token
from ..text import clean, detect, origins

_DEVA = "\u0900-\u0903\u0904-\u0963\u0970-\u097f\u1cd0-\u1cff\ua8e0-\ua8ff"
_JOINERS = "\u200b\u200c\u200d\u2060\ufeff\u00ad\u200e\u200f"
_LATIN = "A-Za-z\u00aa\u00ba\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u02af\u02bc\u1e00-\u1eff"
_ACCENTS = "\u0300-\u036f"
_DIGIT = "0-9\u0966-\u096f"
_STOP = r"\.\.\.+|…|\|\||॥|।|\.|\||[?!]+"

# Marks inside a word that some typing schemes use for a sound: ITRANS .n ~n R^i, Velthuis "n .t, HK and WX need none.
_CODE_WORD = {
    "itrans": r"(?:~[nNm]|[RL]\^[iI]|\.[anmNh](?![a-z])|\.a|N\^|[A-Za-z'_])+",
    "velthuis": r"(?:~[nm]|\"[ns]|\.[rlnmhtdsa]|[A-Za-z'])+",
    "slp1": r"[A-Za-z'~]+",
    "hk": r"[A-Za-z'~]+",
    "wx": r"[A-Za-z']+",
}


@lru_cache(maxsize=None)
def _pattern(script: str) -> re.Pattern[str]:
    latin = _CODE_WORD.get(script, rf"[{_LATIN}](?:[{_LATIN}{_ACCENTS}{_JOINERS}]|['’](?=[{_LATIN}])|(?<=[eo])['’])*")
    if script not in _CODE_WORD:
        latin = rf"(?:['’](?=[a-zāīūṃ]))?{latin}"
    return re.compile(
        rf"(?P<word>[{_JOINERS}]*[{_DEVA}](?:[{_DEVA}{_JOINERS}{_ACCENTS}]|['’](?=[\u0904-\u0939]))*|{latin})"
        rf"|(?P<digit>[{_DIGIT}]+(?:[.,:/](?=[{_DIGIT}])[{_DIGIT}]+)*)"
        rf"|(?P<space>\s+)"
        rf"|(?P<punct>{_STOP}|[,;:()\[\]{{}}<>\"'“”‘’«»‹›/\\\-‐-―*·•=+&%#@_~^`´|])"
        rf"|(?P<other>.)", re.DOTALL)


def pieces(text: str, script: str | None = None) -> list[Token]:
    repaired, edits = clean(text)
    places = origins(text, edits)
    out: list[Token] = []

    def put(start: int, end: int, kind: str) -> None:
        if start == end:
            return
        if out and kind == "other" == out[-1].kind:            # 👨‍👩‍👧 and foreign letters stay together
            start = out.pop().start
        out.append(Token(start=start, end=end, text=text[start:end], kind=kind))

    start, kind = 0, ""
    for match in _pattern(script or detect(repaired)).finditer(repaired):
        at = places[match.start()][0]
        if kind and at > start:
            put(start, at, kind)
            start, kind = at, ""
        if not kind:
            kind = match.lastgroup or "other"
    put(start, len(text), kind or "other")
    return out

"""Does this Hindi or English sentence say the same as ours? Only a safe yes counts; every doubt goes to the learner.

Set aside as making no difference: punctuation, spelling variants, "goes / is going", "जाता है / जा रहा है", articles,
the gender of a verb whose doer is मैं or तुम, a few exact synonyms, and where time and place words stand. Number,
negation, doer and object are never set aside.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence
from functools import lru_cache

_NASAL = re.compile("[ङञणनम]\u094d(?=[क-म])")
_VARIANTS = {"गये": "गए", "गयी": "गई", "गयीं": "गईं", "आये": "आए", "आयी": "आई", "लिये": "लिए", "चाहिये": "चाहिए", "नही": "नहीं", "हे": "है",
             "यह्": "यह",
             "ज्यादा": "अधिक", "पाँच": "पांच", "छः": "छह", "ये": "ये", "वो": "वह", "दफ्तर": "दफ्तर"}
# Exact synonyms in everyday Hindi, as whole words with their inflections.
_SAME_HI = [("शहर", "नगर"), ("स्कूल", "विद्यालय", "पाठशाला"), ("पानी", "जल"), ("किताब", "पुस्तक"), ("किताबें", "पुस्तकें"), ("पेड", "वृक्ष"),
            ("फूल", "पुष्प"),
            ("जंगल", "वन"), ("मंदिर", "देवालय"), ("दोस्त", "मित्र"), ("रास्ता", "मार्ग"), ("अध्यापक", "शिक्षक"), ("अध्यापिका", "शिक्षिका"),
            ("घर", "गृह"), ("लेकिन", "पर", "परंतु", "किंतु", "मगर"), ("और", "तथा", "एवं"), ("रोज", "प्रतिदिन"), ("हमेशा", "सदा"),
            ("दफ्तर", "कार्यालय", "ऑफिस"),
            ("राजा", "नृप"), ("बहुत", "अत्यंत"), ("सिर्फ", "केवल"), ("सुंदर", "खूबसूरत"), ("अब", "अभी"), ("जल्दी", "शीघ्र"), ("गुरु", "गुरुजी"),
            ("लडका", "बालक"),
            ("लडकी", "बालिका"), ("पत्र", "चिट्ठी", "खत"), ("सूरज", "सूर्य"), ("चाँद", "चांद", "चंद्रमा"), ("आदमी", "पुरुष"),
            ("औरत", "महिला", "स्त्री")]
_PLACE_TIME_HI = set("आज कल अब यहाँ वहाँ यहां वहां रोज सुबह शाम हमेशा कभी अभी फिर जल्दी".split())
_SPEAKERS = set("मैं हम तुम तू आप".split())
_COPULA = set("है हैं हूं हो".split())
_ENDING = re.compile("(?<=[\u0915-\u0939\u093e-\u094c])(ता|ती|ते)$")
_FOR_SPEAKER = [(_ENDING, "ता"), (re.compile("(गी|गे)$"), "गा"), (re.compile("^(गई|गए)$"), "गया"), (re.compile("^(थी|थे)$"), "था")]

_CONTRACTED = {"don't": "do not", "doesn't": "does not", "isn't": "is not", "aren't": "are not", "didn't": "did not", "i'm": "i am", "it's": "it is",
               "he's": "he is",
               "she's": "she is", "they're": "they are", "we're": "we are", "you're": "you are", "won't": "will not", "can't": "can not",
               "cannot": "can not",
               "i'll": "i will", "he'll": "he will", "she'll": "she will", "there's": "there is", "that's": "that is", "let's": "let us",
               "wasn't": "was not",
               "what's": "what is", "who's": "who is", "where's": "where is", "weren't": "were not", "haven't": "have not", "hasn't": "has not"}
_ARTICLES = {"a", "an", "the"}
_SAME_EN = [("city", "town"), ("home", "house"), ("big", "large"), ("every", "each"), ("quickly", "fast", "soon"), ("mother", "mom"),
            ("father", "dad"),
            ("teacher", "guru"), ("child", "kid"), ("beautiful", "pretty", "lovely"), ("also", "too"), ("but", "yet")]
_PLACE_TIME_EN = set("today tomorrow yesterday now here there daily always quickly also".split())


def _classes(groups: Sequence[Sequence[str]]) -> dict[str, str]:
    return {w: g[0] for g in groups for w in g}


_HI, _EN = _classes(_SAME_HI), _classes(_SAME_EN)


def same(typed: str, listed: Sequence[str]) -> bool:
    """`listed` holds meanings as in the lessons, marked hi: or en:."""
    language = _language(typed)
    mine = _sentences(typed, language)
    return bool(mine) and any(mine == _sentences(m[3:], language) for m in listed if m.startswith(language))


def opposite(typed: str, listed: Sequence[str]) -> bool:
    """One says that it is so, the other that it is not."""
    language = _language(typed)
    listed = [m[3:] for m in listed if m.startswith(language)]
    return bool(listed) and all(_negative(typed) != _negative(m) for m in listed)


def _negative(text: str) -> bool:
    return bool(re.search(r"(?:^|\s)(?:नहीं|नही|न|मत|बिना)(?=[\s।,?!]|$)|\b(?:not|no|never|none|nobody|nothing|without|cannot)\b|n't\b",
                          text.lower().replace("’", "'")))


def _language(text: str) -> str:
    return "hi" if re.search("[\u0900-\u097f]", text) else "en"


def ours(listed: Sequence[str], typed: str, lang: str) -> str:
    """The meaning to show: in the language the learner wrote, otherwise in theirs."""
    lang = _language(typed) if any(m.startswith(_language(typed)) for m in listed) else lang
    return next((m[3:].strip() for m in listed if m.startswith(lang)), listed[0][3:].strip() if listed else "")


@lru_cache(maxsize=4096)
def _sentences(text: str, language: str) -> tuple[tuple[str, ...], ...]:
    text = unicodedata.normalize("NFC", text).lower().replace("’", "'")
    pieces = [p for p in re.split(r"[।॥.?!|\n]+", text) if p.strip()]
    words = [w for p in pieces for w in (_hindi(p) if language == "hi" else _english(p))]
    free = _PLACE_TIME_HI if language == "hi" else _PLACE_TIME_EN
    names = _HI if language == "hi" else _EN
    movable = sorted(names.get(w, w) for w in words if w in free)
    return tuple([tuple(names.get(w, w) for w in words if w not in free), tuple(movable)]) if words else ()


# ------------------------------------------------------------------ Hindi

def _hindi(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", text).replace("\u093c", "")
    text = _NASAL.sub("ं", unicodedata.normalize("NFC", text).replace("ँ", "ं"))
    words = [_VARIANTS.get(w, w) for w in re.findall("[\u0900-\u0963\u0966-\u097f]+", text)]
    out: list[str] = []
    for w in words:
        if w in ("रहा", "रही", "रहे") and out:       # जा रहा है = जाता है
            out[-1] += {"रहा": "ता", "रही": "ती", "रहे": "ते"}[w]
        else:
            out.append(w)
    if _SPEAKERS & set(out):
        for pattern, one in _FOR_SPEAKER:
            out = [pattern.sub(one, w) for w in out]
    return [w for i, w in enumerate(out) if not (w in _COPULA and i and _ENDING.search(out[i - 1]) and w != "हैं")]


# ------------------------------------------------------------------ English

def _english(text: str) -> list[str]:
    words: list[str] = []
    for w in re.findall(r"[a-z]+(?:'[a-z]+)?", text):
        words += _CONTRACTED.get(w, w).split()
    out: list[str] = []
    i = 0
    while i < len(words):
        w = words[i]
        if w in _ARTICLES:
            i += 1
            continue
        if w in ("am", "is", "are", "do", "does"):
            found = _verb_group(words, i)
            if found:
                said, i = found
                out += said
                continue
        out.append(w)
        i += 1
    return [_stem(w) for w in out]


# Verbs whose forms are brought together; for any other verb the wording must agree.
_VERBS = set("go come read write play eat drink see look sit stand sing dance run walk live sleep bow bring give take speak say know think remember"
             " cook laugh cry ask hear listen fall buy sell do make work serve want like love carry lead dwell stay study teach learn forget fly swim".split())


def _verb_group(words: list[str], i: int) -> tuple[list[str], int] | None:
    """is (not) going, does (not) go -> (not) go, keeping whether the doer is one or many."""
    one = "one" if words[i] in ("is", "does") else "many"
    j = i + 1
    negative = j < len(words) and words[j] == "not"
    j += negative
    if j >= len(words):
        return None
    verb = words[j]
    if words[i] in ("am", "is", "are"):
        if not verb.endswith("ing"):
            return None
        base = _base(verb[:-3])
    else:
        base = verb if verb in _VERBS else None
    if base is None:
        return None
    return ([*(["not"] if negative else []), base + ("s" if one == "one" else "")], j + 1)


def _base(stem: str) -> str | None:
    for candidate in (stem, stem + "e", stem[:-1]):
        if candidate in _VERBS:
            return candidate
    return None


def _stem(word: str) -> str:
    """goes and gos, studies and studys: one spelling. The s itself stays, for it tells one doer from many."""
    if word.endswith("ies"):
        return word[:-3] + "ys"
    if word.endswith("oes") or word.endswith(("ches", "shes")):
        return word[:-2] + "s"
    return word


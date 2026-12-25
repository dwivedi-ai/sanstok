"""Search keys: many spellings of one word lead to the same key.

- `fold`      SLP1 without the differences that never separate two words (class nasal or anusvara, final s, r, visarga)
- `skeleton`  the word as someone types it on an English keyboard: krishna, krsna, Krishn -> one key
- `english`, `hindi`  the usual shape of a gloss or a query in those languages
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from itertools import combinations, pairwise

_STOPS = "kKgGcCjJwWqQtTdDpPbB"
_NASAL = re.compile(rf"[NYRnm](?=[{_STOPS}])|[nm](?=[Szsh])|m$")
_AFTER_R = re.compile(r"(?<=r)([kgcjwqtdpbmyvln])\1")
_AFTER_R_ASPIRATE = re.compile(r"(?<=r)(kK|gG|cC|jJ|wW|qQ|tT|dD|pP|bB)")


def plain_after_r(slp1: str) -> str:
    """ardDa and arDa, Darmma and Darma: a consonant may be doubled after r (8.4.46), and is one word with the plain spelling."""
    return _AFTER_R_ASPIRATE.sub(lambda m: m[1][1], _AFTER_R.sub(r"\1", slp1))


_STRONG = ((re.compile(r"(?<=.)ant$"), "at"), (re.compile(r"(?<=[yv])[aA]Ms$"), "as"), (re.compile(r"^ahar$"), "ahan"))


def usual_stem(stem: str) -> str:
    """Western word lists give some stems in their strong shape. mahant, SreyaMs, vidvAMs and ahar are mahat, Sreyas, vidvas, ahan."""
    for strong, usual in _STRONG:
        stem = strong.sub(usual, stem)
    return stem


def fold(slp1: str) -> str:
    slp1 = usual_stem(slp1)
    s = plain_after_r(slp1.replace("'", "").replace("cC", "C").replace("x", "f"))
    s = _NASAL.sub("M", s)
    return s[:-1] + "H" if s[-1:] in ("s", "r") and len(s) > 1 else s


_SKELETON = str.maketrans({
    "A": "a", "I": "i", "U": "u", "f": "ri", "F": "ri", "x": "l", "X": "l", "E": "ai", "O": "au",
    "K": "kh", "G": "gh", "C": "c", "J": "jh", "W": "th", "Q": "dh", "T": "th", "D": "dh", "P": "ph", "B": "bh",
    "w": "t", "q": "d", "N": "n", "Y": "n", "R": "n", "M": "n", "S": "s", "z": "s", "H": "", "'": "", "~": "n",
})


def skeleton(slp1: str) -> str:
    return _squeeze(slp1.translate(_SKELETON))


def latin_skeleton(typed: str) -> str:
    """The same key for text typed without diacritics."""
    s = unicodedata.normalize("NFD", typed.lower())
    s = "".join(c for c in s if c.isascii() and c.isalpha())
    for a, b in (("chh", "c"), ("ch", "c"), ("sh", "s"), ("x", "ks"), ("w", "v"), ("aa", "a"), ("ee", "i"), ("ii", "i"),
                 ("oo", "u"), ("uu", "u"), ("z", "j"), ("f", "ph"), ("q", "k")):
        s = s.replace(a, b)
    if s.endswith(("ah", "ih", "uh")):          # visarga
        s = s[:-1]
    return _squeeze(s)


def _squeeze(s: str) -> str:
    s = re.sub(r"(.)\1+", r"\1", s)
    s = re.sub(r"(?<=[kgcjtdpb])h(?=[kgcjtdpb]h)", "", s)
    s = re.sub(r"[td](?=[td]h)", "", s)
    s = s.replace("gy", "jn").replace("gn", "jn")
    s = re.sub(r"r[iu]", "r", s)                # kfzRa, krishna, krushna
    s = re.sub(r"m(?=[^aeiou])", "n", s)
    return s[:-1] if len(s) > 2 and s.endswith("a") else s


# ---------------------------------------------------------------- English

_IRREGULAR = {
    "men": "man", "women": "woman", "children": "child", "feet": "foot", "teeth": "tooth", "mice": "mouse", "geese": "goose",
    "people": "people", "wives": "wife", "lives": "life", "leaves": "leaf", "knives": "knife", "oxen": "ox",
    "went": "go", "gone": "go", "came": "come", "saw": "see", "seen": "see", "ate": "eat", "eaten": "eat", "drank": "drink",
    "drunk": "drink", "gave": "give", "given": "give", "took": "take", "taken": "take", "wrote": "write", "written": "write",
    "spoke": "speak", "spoken": "speak", "said": "say", "told": "tell", "heard": "hear", "knew": "know", "known": "know",
    "thought": "think", "made": "make", "did": "do", "done": "do", "slept": "sleep", "sat": "sit", "stood": "stand",
    "ran": "run", "fell": "fall", "fallen": "fall", "bought": "buy", "sold": "sell", "brought": "bring", "found": "find",
    "lost": "lose", "won": "win", "sang": "sing", "sung": "sing", "taught": "teach", "got": "get", "was": "be", "were": "be",
    "is": "be", "are": "be", "am": "be", "been": "be", "has": "have", "had": "have", "became": "become", "began": "begin",
}
_BRITISH = {
    "color": "colour", "honor": "honour", "favor": "favour", "flavor": "flavour", "labor": "labour", "neighbor": "neighbour",
    "gray": "grey", "center": "centre", "plow": "plough", "jewelry": "jewellery", "favorite": "favourite", "behavior": "behaviour",
    "humor": "humour", "odor": "odour", "vapor": "vapour", "mold": "mould", "fulfill": "fulfil", "traveler": "traveller",
}
_LEAD = re.compile(r"^(?:to be |to |a |an |the |one's |be )(?=\w)")


@lru_cache(maxsize=65536)
def english(text: str) -> str:
    """One gloss or query, bare: 'To go (away)' -> 'go'."""
    s = unicodedata.normalize("NFD", text)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)
    s = re.sub(r"[^a-z0-9' -]", " ", s).replace("-", " ")
    s = re.sub(r"\s+", " ", s).strip(" '")
    s = _LEAD.sub("", s)
    return " ".join(_BRITISH.get(w, w) for w in s.split())


def english_variants(term: str) -> list[str]:
    """The term, then its dictionary form: 'trees' -> 'tree', 'running' -> 'run'."""
    out = [term]
    head, _, last = term.rpartition(" ")
    prefix = f"{head} " if head else ""
    if last in _IRREGULAR:
        out.append(prefix + _IRREGULAR[last])
    for end, new in (("ies", "y"), ("sses", "ss"), ("es", ""), ("es", "e"), ("s", ""), ("ied", "y"), ("ed", ""), ("ed", "e"),
                     ("ing", ""), ("ing", "e")):
        if last.endswith(end) and len(last) - len(end) >= 2 and not (end == "s" and last.endswith(("ss", "us", "is"))):
            stem = last[: -len(end)] + new
            out.append(prefix + stem)
            if end in ("ed", "ing") and new == "" and len(stem) > 3 and stem[-1] == stem[-2]:
                out.append(prefix + stem[:-1])
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- Hindi

_HINDI = str.maketrans({"ँ": "ं", "़": "", "ॉ": "ा", "ऑ": "आ", "ॅ": "", "\u200d": "", "\u200c": "", "ः": ""})
_CLASS_NASAL = re.compile(r"[ङञणनम]्(?=[कखगघचछजझटठडढतथदधपफबभ])")


@lru_cache(maxsize=65536)
def hindi(text: str) -> str:
    s = unicodedata.normalize("NFD", text)
    s = unicodedata.normalize("NFC", s.replace("़", "")).translate(_HINDI)
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)
    s = _CLASS_NASAL.sub("ं", s)
    s = s.replace("िये", "िए").replace("ाये", "ाए").replace("ायी", "ाई").replace("यी ", "ई ")
    s = re.sub(r"[^\u0900-\u097F ]|[।॥]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def hindi_variants(term: str) -> list[str]:
    """The term, then its dictionary form: लड़के -> लड़का, किताबें -> किताब."""
    out = [term]
    for end, news in (("ियां", ["ी"]), ("ियों", ["ी", "ि"]), ("ुओं", ["ू", "ु"]), ("ाओं", ["ा"]), ("ाएं", ["ा"]), ("ें", [""]),
                      ("ों", ["", "ा"]), ("े", ["ा"]), ("ी", ["ा"]), ("ता है", ["ना"]), ("ती है", ["ना"]), ("ता", ["ना"])):
        if term.endswith(end) and len(term) - len(end) >= 1:
            out += [term[: -len(end)] + new for new in news]
    return list(dict.fromkeys(out))


_UNIT = re.compile(r"[kgcjtdpb]h|[^aeiou\s]")


def as_spoken(typed: str) -> list[str]:
    """Skeletons of the Hindi words that may be meant by one typed as it is spoken, likeliest first.

    likhna, padhna: the spelling has an "a" that nobody hears (लिखना). behen, kehna: before h an "a" sounds like "e" (बहन, कहना).
    subah: here the h is a letter and no visarga (सुबह).
    """
    plain = " ".join(latin_skeleton(w) for w in typed.split())
    if not re.search("[aeiou]", plain):                                            # xq, 12: nobody speaks so
        return []
    out = [plain]
    if re.search(r"[aiu]h$", typed.lower()):
        out.insert(0, " ".join([*plain.split()[:-1], latin_skeleton(typed.split()[-1] + "t")[:-1]]))
    if (verb := re.sub(r"nna$", "nana", typed.lower())) != typed.lower():         # sunna, jaanna: सुनना, जानना
        out.append(" ".join(latin_skeleton(w) for w in verb.split()))
    if re.search(r"[aeiou][kt]$", plain):                                          # bhook, haat: भूख, हाथ
        out.append(plain + "h")
    if re.search(r"[aeiou]sn", plain):                                             # hasna, phasna: हँसना, फँसना
        out.append(re.sub(r"(?<=[aeiou])sn", "nsn", plain))
    if "eh" in plain:
        out += [re.sub("eh(?:e(?=[^aeiou]))?", lambda m: "aha" if len(m[0]) > 2 else "ah", plain)]
    return list(dict.fromkeys(v for skeleton in out for v in _with_unspoken_a(skeleton)))


def _with_unspoken_a(skeleton: str) -> list[str]:
    gaps = [a.end() for a, b in pairwise(_UNIT.finditer(skeleton)) if a.end() == b.start()][:4]
    out = [skeleton]
    for size in range(1, len(gaps) + 1):
        for chosen in combinations(gaps, size):
            word = skeleton
            for at in reversed(chosen):
                word = word[:at] + "a" + word[at:]
            out.append(word)
    return out


def deletes(key: str) -> set[str]:
    """All ways to drop one letter. Two keys within one slip of each other share at least one of these."""
    return {key, *(key[:i] + key[i + 1:] for i in range(len(key)))}

"""One search box for everything: Sanskrit in any script and any form, Hindi, English, beginnings and slips of the finger.

Each way of reading the query proposes entries with a score between 0 and 1; the best score of an entry counts.
A word that is typed exactly, or whose central meaning is asked for, comes before partial and doubtful matches,
and within each kind the common word comes first.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Literal

from ..contracts import Features, Form, Hit, Lang, SearchResult, sa
from ..text import normalize, readings, to_slp1
from . import derived, keys, store
from .lookup import feature, kosha_numbers, prior

Matched = Literal["lemma", "form", "english", "hindi", "prefix", "fuzzy"]
_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_EXACT = 0.15                                       # what a word gets for having exactly this meaning, however rare it is
_DIACRITIC = re.compile(r"[^\x00-\x7F]")


@dataclass(slots=True)
class Found:
    n: int
    score: float
    matched: Matched
    word: str = ""
    f: int = 0                                      # number of the features in the index of forms
    features: Features | None = None                # or the features themselves, from the Kosha


# Little words that carry no meaning of their own in a phrase, and tell which language it is in.
_LITTLE = {
    "en": frozenset("a an the my your his her its our their this that these those of to in on at for from by with and or is am are was were be been".split()),
    "hi": frozenset("mera meri mere tera teri tere hamara hamari hamare tumhara tumhari tumhare apna apni apne uska uski uske iska iski iske "
                    "ka ki ke ko ne se mein aur hai hain tha thi wala wali wale vala vali vale".split()),
    "deva": frozenset("मेरा मेरी मेरे तेरा तेरी तेरे हमारा हमारी हमारे तुम्हारा तुम्हारी तुम्हारे आपका आपकी आपके अपना अपनी अपने उसका उसकी उसके इसका इसकी इसके "
                      "का की के को ने से में पर और या है हैं था थे थी हो वाला वाली वाले".split()),
}


@dataclass
class Pool:
    best: dict[int, Found] = field(default_factory=dict)
    exact: set[int] = field(default_factory=set)    # found by the whole query, not by a part of it

    def add(self, n: int, score: float, matched: Matched, word: str = "", f: int = 0,
            features: Features | None = None) -> None:
        old = self.best.get(n)
        if old is None or score > old.score:
            self.best[n] = Found(n, min(score, 1.0), matched, word, f, features)

    def top(self, limit: int) -> list[Found]:
        return sorted(self.best.values(), key=lambda x: (-round(x.score, 4), x.n))[:limit]

    def strong(self, at_least: float) -> int:
        return sum(1 for x in self.best.values() if x.score >= at_least)


def _after(prefix: str) -> str:
    """The first string that does not begin with the prefix, for a range query."""
    return prefix[:-1] + chr(ord(prefix[-1]) + 1)


# ---------------------------------------------------------------- Sanskrit

def _lemmas(pool: Pool, slp1: str, weight: float = 1.0) -> None:
    db = store.connection()
    for table in store.tables("entry"):
        for n, lemma, pop in db.execute(f"SELECT n, lemma, pop FROM {table} WHERE fold = ? ORDER BY pop DESC LIMIT 30", (keys.fold(slp1),)):
            exact = 1.0 if lemma == slp1 else 0.97
            pool.exact.add(n)
            pool.add(n, weight * exact * (0.55 + 0.45 * pop), "lemma")
    for n, pop in db.execute("SELECT n, pop FROM spelled JOIN entry USING(n) WHERE spelled.fold = ? ORDER BY pop DESC LIMIT 30", (keys.fold(slp1),)):
        pool.exact.add(n)
        pool.add(n, weight * 0.93 * (0.55 + 0.45 * pop), "lemma")


def _forms(pool: Pool, words: Iterable[str], weight: float = 1.0) -> None:
    db = store.connection()
    for word in map(keys.plain_after_r, words):
        for n, f, pop in db.execute("SELECT form.n, form.f, entry.pop FROM form JOIN entry ON entry.n = form.n WHERE form.word = ?", (word,)):
            pool.add(n, weight * (0.48 + 0.44 * pop + 0.04 * prior(feature(f))), "form", word, f)


def _made(pool: Pool, slp1: str, weight: float = 1.0) -> None:
    """sundaratA, viSAlatara: no entry, but the word it is made from has one."""
    if any(x.matched in ("lemma", "form") and x.score >= 0.4 * weight for x in pool.best.values()):
        return
    for n, pop, found in derived.made_from(keys.plain_after_r(slp1), typed=True)[:6]:
        pool.add(n, weight * 0.94 * (0.55 + 0.45 * pop), "form", slp1, features=found.features)


def _by_skeleton(pool: Pool, typed: str, weight: float) -> None:
    """Letters without diacritics. A word spelled letter for letter like the query is preferred to one that only sounds like it."""
    db, skel = store.connection(), keys.latin_skeleton(typed)
    if not skel:
        return
    plain = "".join(c for c in typed.lower() if c.isalpha())
    for table in store.tables("entry"):
        for n, lemma, pop in db.execute(f"SELECT n, lemma, pop FROM {table} WHERE skel = ? ORDER BY pop DESC LIMIT 40", (skel,)):
            pool.add(n, weight * _closeness(plain, lemma) * (0.55 + 0.45 * pop), "lemma")
    for n, pop in db.execute("SELECT n, pop FROM spelled JOIN entry USING(n) WHERE spelled.skel = ? ORDER BY pop DESC LIMIT 20", (skel,)):
        pool.add(n, weight * 0.85 * (0.55 + 0.45 * pop), "lemma")
    words = [w for w, in db.execute("SELECT word FROM form_skel WHERE skel = ? ORDER BY pop DESC LIMIT 12", (skel,))]
    for word in words:
        _forms(pool, [word], weight * _closeness(plain, word))


def _closeness(typed: str, slp1: str) -> float:
    iast = unicodedata.normalize("NFD", sa(slp1).iast)
    bare = "".join(c for c in iast if c.isascii() and c.isalpha())
    popular = bare.replace("cch", "chchh").replace("c", "ch") if "c" in bare else bare
    spelled = {bare, popular, popular.replace("chhh", "chh"), _popular(slp1)}
    if typed in spelled:
        return 1.0
    return 0.93 if typed + "a" in spelled else 0.78


_POPULAR = str.maketrans({"A": "a", "I": "i", "U": "u", "f": "ri", "F": "ri", "x": "l", "E": "ai", "O": "au", "K": "kh", "G": "gh", "c": "ch",
                          "C": "chh", "J": "jh", "W": "th", "Q": "dh", "T": "th", "D": "dh", "P": "ph", "B": "bh", "w": "t", "q": "d",
                          "N": "n", "Y": "n", "R": "n", "M": "m", "S": "sh", "z": "sh", "H": "h", "'": ""})


def _popular(slp1: str) -> str:
    """As newspapers print it: Krishna, Shiva, Chandra."""
    return slp1.translate(_POPULAR)


def _beginnings(pool: Pool, column: str, key: str, weight: float = 1.0) -> None:
    if len(key) < 2:
        return
    db = store.connection()
    limit = 25
    sql = f"SELECT n, pop, length({column}) FROM entry WHERE {column} >= ? AND {column} < ? ORDER BY pop DESC LIMIT ?"
    for n, pop, length in db.execute(sql, (key, _after(key), limit)):
        pool.add(n, weight * (0.22 + 0.3 * pop + 0.08 * len(key) / length), "prefix")


# ---------------------------------------------------------------- English and Hindi

def _english(pool: Pool, query: str, weight: float = 1.0) -> float:
    """Entries with this meaning. Returns the best score, to judge whether the query was an English word at all."""
    db, term = store.connection(), keys.english(query)
    verb = bool(re.match(r"to\s+\w", query.strip().lower()))
    best = 0.0
    for i, variant in enumerate(keys.english_variants(term) if term else ()):
        rows = [(n, s) for t in store.tables("term_en") for n, s in db.execute(f"SELECT n, score FROM {t} WHERE term = ? ORDER BY score DESC LIMIT 60", (variant,))]
        for n, score in rows:
            if verb and not _is_verb(n):
                score *= 0.6
            score = weight * (_EXACT + (1 - _EXACT) * score) * (1.0 if i == 0 else 0.96)
            best = max(best, score)
            pool.exact.add(n)
            pool.add(n, score, "english")
        if rows:
            break
    return best


def _is_verb(n: int) -> bool:
    row = store.connection().execute("SELECT pos FROM entry WHERE n = ?", (n,)).fetchone()
    return bool(row) and row[0] == "v"


def _english_text(pool: Pool, query: str) -> None:
    """Some words of the query somewhere in the glosses."""
    words = re.findall(r"[a-z]+", keys.english(query))
    if not words:
        return
    match = " ".join(f'"{w}"' for w in words)
    several = 0.12 if len(words) > 1 else 0.0
    for table in store.tables("text_en"):
        for n in _first_matches(table, match):
            pool.add(n, 0.1 + 0.25 * _pop(n) + several, "english")


def _first_matches(table: str, match: str) -> list[int]:
    """Rows are numbered from the commonest word down, so the first matches are the ones to show; ranking them all would be slow."""
    return [n for n, in store.connection().execute(f"SELECT rowid FROM {table} WHERE {table} MATCH ? ORDER BY rowid LIMIT 40", (match,))]


def _pop(n: int) -> float:
    row = store.connection().execute("SELECT pop FROM entry WHERE n = ?", (n,)).fetchone()
    return row[0] if row else 0.0


def _english_beginnings(pool: Pool, query: str) -> None:
    term = keys.english(query)
    if len(term) < 3:
        return
    sql = "SELECT n, score FROM term_en WHERE term > ? AND term < ? ORDER BY score DESC LIMIT 25"
    for n, score in store.connection().execute(sql, (term, _after(term))):
        pool.add(n, 0.15 + 0.35 * score, "prefix")


def _hindi(pool: Pool, term: str, column: str = "term", weight: float = 1.0) -> float:
    db, best = store.connection(), 0.0
    variants = keys.hindi_variants(term) if column == "term" else keys.as_spoken(term)
    for i, variant in enumerate(variants):
        rows = db.execute(f"SELECT n, score FROM term_hi WHERE {column} = ? ORDER BY score DESC LIMIT 40", (variant,)).fetchall()
        for n, score in rows:
            score = weight * (_EXACT + (1 - _EXACT) * score) * (1.0 if i == 0 else 0.95)
            best = max(best, score)
            pool.exact.add(n)
            pool.add(n, score, "hindi")
        # The bridge knows many more Hindi words, but goes round by English, so it counts for less.
        name = "hindi" if column == "term" else "skel"
        for english, strength in db.execute(f"SELECT english, strength FROM bridge WHERE {name} = ? ORDER BY strength DESC LIMIT 4", (variant,)).fetchall():
            for n, score in db.execute("SELECT n, score FROM term_en WHERE term = ? ORDER BY score DESC LIMIT 12", (english,)):
                pool.exact.add(n)
                pool.add(n, score * strength * weight * (0.95 if i == 0 else 0.9), "hindi")
                best = max(best, score * strength * weight)
        if best and column == "term":                       # what is typed by ear can be several words
            break
    return best


def _unheard_nasal(pool: Pool, skeleton: str, weight: float) -> None:
    """Few people type the nasal at the end of a word: maa for माँ."""
    for term, n, score in store.connection().execute(
            "SELECT term, n, score FROM term_hi WHERE skel = ? ORDER BY score DESC LIMIT 40", (skeleton + "n",)):
        if term.endswith("ं"):
            pool.add(n, weight * 0.97 * (_EXACT + (1 - _EXACT) * score), "hindi")


def _hindi_text(pool: Pool, term: str) -> None:
    words = " ".join(f'"{w}"' for w in term.split())
    for n in _first_matches("text_hi", words):
        pool.add(n, 0.25 + 0.25 * _pop(n), "hindi")


# ---------------------------------------------------------------- slips

def _slips(pool: Pool, key: str, kinds: tuple[str, ...]) -> None:
    """One letter missing, added, changed, or two neighbours swapped."""
    if len(key) < 4:
        return
    db = store.connection()
    marks = ",".join("?" * len(dropped := sorted(keys.deletes(key))))
    seen: dict[tuple[str, str], float] = {}
    for kind, term, pop in db.execute(f"SELECT kind, term, pop FROM slip WHERE key IN ({marks})", dropped):
        if kind in kinds and _one_slip(key, term):
            seen[kind, term] = pop
    for (kind, term), _ in sorted(seen.items(), key=lambda x: -x[1])[:8]:
        same_start = 1.0 if term[0] == key[0] else 0.8
        if kind == "sa":
            for n, pop in db.execute("SELECT n, pop FROM entry WHERE skel = ? ORDER BY pop DESC LIMIT 4", (term,)):
                pool.add(n, same_start * (0.25 + 0.3 * pop), "fuzzy")
        else:
            table, column = ("term_en", "term") if kind == "en" else ("term_hi", "skel")
            for n, score in db.execute(f"SELECT n, score FROM {table} WHERE {column} = ? ORDER BY score DESC LIMIT 4", (term,)):
                pool.add(n, same_start * (0.2 + 0.4 * score), "fuzzy")


def _one_slip(a: str, b: str) -> bool:
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:] or (a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:])
    return a[i + 1:] == b[i:] if len(a) > len(b) else a[i:] == b[i + 1:]


# ---------------------------------------------------------------- the query

def search(q: str, lang: Lang | None = None, limit: int = 20) -> SearchResult:
    """`lang` says in which language a meaning was typed; without it the query is tried as everything it could be."""
    query = unicodedata.normalize("NFC", q).strip().strip("।॥.?!,;:\"“”")
    pool, read_as = _read(query, lang)
    top = pool.top(limit) if len(query.split()) < 2 else _phrase(pool, query, lang)[:limit]
    entries = store.by_numbers(x.n for x in top)
    hits = [Hit(entry=entries[x.n], matched=x.matched, form=_form(x), score=round(x.score, 4)) for x in top if x.n in entries]
    return SearchResult(query=q, read_as=[sa(r) for r in read_as], hits=hits)


_ONES = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
# The numbers that are one word in Sanskrit, by their English names, which is how the dictionary knows them.
_NUMBERS = {0: "zero", **dict(enumerate(_ONES, 1)), **{20 + 10 * i: ten for i, ten in enumerate(_TENS)},
            **{20 + 10 * i + j: f"{ten}-{one}" for i, ten in enumerate(_TENS) for j, one in enumerate(_ONES[:9], 1)},
            100: "hundred", 1000: "thousand", 100_000: "hundred thousand", 10_000_000: "ten million"}


def _read(query: str, lang: Lang | None) -> tuple[Pool, list[str]]:
    pool = Pool()
    if not query:
        return pool, []
    if re.fullmatch(r"\d{1,8}", query):
        if spoken := _NUMBERS.get(int(query)):
            _english(pool, spoken)
        return pool, []
    if not _DEVANAGARI.search(query):
        return pool, _latin(pool, query, lang)
    slp1 = normalize(to_slp1(query, "devanagari").strip())
    _lemmas(pool, slp1, 1.0 if lang != "hi" else 0.7)
    _forms(pool, [slp1], 1.0 if lang != "hi" else 0.7)
    if not any(x.matched == "form" for x in pool.best.values()):
        _kosha(pool, slp1)
    _made(pool, slp1, 1.0 if lang != "hi" else 0.7)
    term = keys.hindi(query)
    _hindi(pool, term)
    _beginnings(pool, "fold", keys.fold(slp1).rstrip("HM") if len(slp1) > 3 else slp1)
    if pool.strong(0.45) < 5:
        _hindi_text(pool, term)
    if pool.strong(0.3) < 2 and not pool.strong(0.6):       # a word that is known needs no guesses beside it
        _by_skeleton(pool, sa(slp1).iast, 0.75)
        _slips(pool, keys.skeleton(slp1), ("sa", "hi"))
    return pool, [slp1]


def _phrase(pool: Pool, query: str, lang: Lang | None) -> list[Found]:
    """Several words: first what the whole phrase means, then its words one by one, in the order of the query."""
    whole = [x for x in pool.top(len(pool.best)) if x.n in pool.exact]
    if len(whole) >= 3:
        return pool.top(len(pool.best))
    out = {x.n: x for x in whole}
    words = [w.strip("।॥.?!,;:\"“”'()") for w in query.split()]
    little = {name for name, listed in _LITTLE.items() if any(w.lower() in listed for w in words)}
    telling = [w for w in words if w and not any(w.lower() in listed for listed in _LITTLE.values())] or words
    if lang is None and len(little) == 1:
        lang = "en" if little == {"en"} else "hi"
    for word in dict.fromkeys(telling[:6]):
        for x in _best_of(_read(word, lang)[0]):
            out.setdefault(x.n, x)
    if len(out) == len(whole):                              # no word is known: what is left are glosses that mention them
        return pool.top(len(pool.best))
    best, found = 0.0, list(out.values())
    for x in reversed(found):                               # the order is the answer, so the scores follow it
        best = x.score = max(best, x.score)
    return found


def _best_of(pool: Pool) -> list[Found]:
    """The one or two entries a word of a phrase stands for."""
    top = pool.top(2)
    if not top or top[0].score < 0.3:
        return []
    return [x for x in top if x is top[0] or (x.score >= 0.7 * top[0].score and x.matched not in ("prefix", "fuzzy"))]


def _latin(pool: Pool, query: str, lang: Lang | None) -> list[str]:
    marked = bool(_DIACRITIC.search(query)) or bool(re.search(r"[a-z][A-Z]|[RnM]\w*[A-Z]|\.[a-z]|~n|\^", query))
    english = 0.0 if marked or lang == "hi" else _english(pool, query)
    sanskrit = 0.7 if lang else 1.0
    guesses: list[str] = []
    if marked:
        slp1 = normalize(to_slp1(query).strip())
        guesses = [slp1]
        _lemmas(pool, slp1)
        _forms(pool, [slp1])
        if re.fullmatch(r"[A-Za-z]+", query):                       # SLP1, the code of the program itself
            _lemmas(pool, normalize(query), 0.98)
            _forms(pool, [normalize(query)], 0.98)
        if not any(x.matched == "form" for x in pool.best.values()):
            _kosha(pool, slp1)
        _made(pool, slp1)
        if not pool.best:
            _by_skeleton(pool, query, 0.9)
    elif " " not in query:
        # An English word that only sounds like a Sanskrit one ("tree", tri) should not bring it to the top.
        heard = sanskrit * (0.93 if english < 0.6 else 0.75)
        _by_skeleton(pool, query, heard)
        guesses = readings(query)                                  # likely letter strings; only those that are words count
        for guess in guesses:
            _lemmas(pool, guess, 0.85 * heard)
        _forms(pool, guesses, 0.85 * heard)
        if re.search(r"[fxzwq]", query):                             # SLP1 without capitals: vfkza
            _lemmas(pool, query, 0.85)
        if english < 0.4 and not any(x.matched == "form" for x in pool.best.values()):
            for guess in guesses[:12]:
                _kosha(pool, guess, 0.75 * heard)
        if english < 0.4:
            for guess in guesses[:12]:
                _made(pool, guess, 0.85 * heard)
    if lang != "en" and not marked:
        _hindi(pool, query, "skel", 0.8 if english < 0.6 else 0.5)
        if query[-1:] in "aeiou":
            _unheard_nasal(pool, " ".join(keys.latin_skeleton(w) for w in query.split()), 0.8 if english < 0.6 else 0.5)
    if not marked:
        if lang != "hi":
            if english < 0.5:
                _english_text(pool, query)
            _english_beginnings(pool, query)
        if " " not in query:
            _beginnings(pool, "skel", keys.latin_skeleton(query), 0.9)
    else:
        _beginnings(pool, "fold", keys.fold(guesses[0]).rstrip("HM") if len(guesses[0]) > 3 else guesses[0])
    sure = sum(1 for x in pool.best.values() if x.score >= 0.6 or (x.score >= 0.5 and not x.features))
    if english < 0.25 and sure < 2 and " " not in query:
        kinds = ("sa", "en") if lang == "en" else ("sa", "hi") if lang == "hi" else ("sa", "en", "hi")
        _slips(pool, keys.latin_skeleton(query), tuple(k for k in kinds if k != "en"))
        if "en" in kinds:
            _slips(pool, keys.english(query), ("en",))
    words = [x.word or _lemma(x.n) for x in pool.top(12) if x.matched in ("lemma", "form")]
    return list(dict.fromkeys(words))[:3] or guesses[:1]


def _lemma(n: int) -> str:
    table = "vaidya_entry" if n >= 10_000_000 else "entry"
    return store.connection().execute(f"SELECT lemma FROM {table} WHERE n = ?", (n,)).fetchone()[0]


def _kosha(pool: Pool, slp1: str, weight: float = 0.9) -> None:
    """Forms from the Kosha: a proposal, so it stands behind forms of our own making."""
    for n, pop, features in kosha_numbers(slp1):
        pool.add(n, weight * (0.48 + 0.4 * pop + 0.04 * prior(features)), "form", slp1, features=features)


def _form(x: Found) -> Form | None:
    if x.matched != "form":
        return None
    return Form(text=sa(x.word), features=x.features or feature(x.f))

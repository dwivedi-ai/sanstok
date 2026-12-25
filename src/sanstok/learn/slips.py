"""How far is a word from the word we expected, and what is the difference called?

First the dictionary is asked: is it another form of the same word? If so, the difference is number, case, tense ...
Only then letters are compared. Nothing here says that a word is wrong merely because we do not know it.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from .. import sandhi
from ..contracts import Features
from . import typical, words
from .in_place import Place
from .typed import fold

Kind = Literal[
    "visarga", "final-m", "halant", "length", "sibilant", "natva", "breath", "letters",           # spelling
    "number", "case", "gender", "person", "time", "voice", "shape", "vocative", "ending",         # another form of the same word
    "pada", "augment",                                                                             # -ti for -te; a past without its a-
    "past",                                                                                        # another past of the same verb
    "form",                                                                                        # a form that no table has
    "stem",                                                                                        # no ending at all
    "causative",                                                                                   # doing for making someone do
    "variant",                                                                                     # another permitted form: right
    "compound",                                                                                    # our word with another in one
    "word", "unknown",                                                                             # another word
    "missing", "extra", "copula", "space", "avagraha", "sandhi", "order",                          # seen only in a sentence
]
SPELLING = {"visarga", "final-m", "halant", "length", "sibilant", "natva", "breath", "letters", "space", "avagraha", "sandhi"}
FORMS = {"number", "case", "gender", "person", "time", "voice", "shape", "vocative", "ending", "pada", "augment", "form", "stem", "causative"}

_PAST = {"lan", "lun", "lit"}
_PAST_KRT = {"ta", "tavat"}
_LENGTH = str.maketrans("AIUFX", "aiufx")
_SIBILANT = str.maketrans("Szs", "sss")
_BREATH = str.maketrans("KGCJWQTDPB", "kgcjwqtdpb")
_ROOF = str.maketrans("wWqQ", "tTdD")
_TO_PARASMAI = (("nte", "nti"), ("te", "ti"), ("se", "si"), ("e", "Ami"), ("ntAm", "ntu"), ("tAm", "tu"), ("nta", "n"), ("ta", "t"),
                ("Amahe", "AmaH"))
_LIKELY = 0.85
_CLEAR = 0.9                                       # a reading this close to the likeliest one may be what our answer means
_COST = {"missing": 4.0, "extra": 4.0, "variant": 0.1, "past": 2.5, "form": 3.0, "ending": 3.0, "compound": 3.0, "word": 6.0, "unknown": 7.0}


_SMALL_WORDS = {"eva", "api", "ca", "tu", "hi", "iti", "Kalu"}


@dataclass(frozen=True)
class Slip:
    kind: Kind
    expected: str = ""
    typed: str = ""
    want: Features | None = None                   # what our word is, and what the learner's is
    have: Features | None = None
    entry_id: str = ""                             # of the learner's word when the kind is "word"

    @property
    def small(self) -> bool:
        """The right idea with one thing to put right."""
        return self.kind in SPELLING | FORMS - {"ending"} | {"copula", "missing", "order"}

    @property
    def cost(self) -> float:
        if self.kind == "extra" and self.typed in _SMALL_WORDS:
            return 2.5
        return _COST.get(self.kind, 2.0 if self.kind in FORMS else 1.0)


@lru_cache(maxsize=8192)
def compare(expected: str, typed: str, place: Place | None = None) -> Slip:
    """Name the difference between two words. The two must differ. `place` is where ours stands in its sentence."""
    if fold(expected) == fold(typed):
        return Slip("variant", expected, typed)
    if kind := _ending_lost(expected, typed):
        return Slip(kind, expected, typed)
    ours, mine = _meant(expected, place), words.readings(typed)
    if typed in typical.WRONG_FORMS and expected in typical.WRONG_FORMS[typed]:
        return Slip("form", expected, typed, ours[0].features if ours else None)
    if ours and _bare_stem(ours[0], typed) and not any(r.entry_id == ours[0].entry_id for r in mine):
        return Slip("stem", expected, typed, ours[0].features)
    found = _same_word(expected, typed, ours, mine, place)
    if found and found.kind == "variant" and typed in words.permitted(ours[0].entry_id, ours[0].features.model_copy(update={"pada": None})):
        return found                               # not on a far-fetched reading: liKanti and liKati are both vocatives of a participle
    if found and found.kind == "variant":
        found = _same_word(expected, typed, ours[:1], mine)
    if other := _wrong_verb_ending(expected, typed, ours):
        return other
    if not found and _compound(expected, typed, ours):
        return Slip("compound", expected, typed, ours[0].features if ours else None)
    if found and found.kind != "vocative":
        return found
    if found and _bare_stem(ours[0], typed):       # puzpa for puzpe: nobody is being called, the ending is missing
        return Slip("stem", expected, typed, found.want, found.have)
    if other := _wrong_pattern(expected, typed, ours, _well_known(mine)):
        return other
    kind = _letters(expected, typed)
    if found:
        return Slip(kind or "vocative", expected, typed, found.want, found.have)
    if kind and (kind != "letters" or not mine or max(r.score for r in mine) < 0.4):
        return Slip(kind, expected, typed)
    if other := _other_derived(expected, typed, ours, mine):
        return other
    if mine:
        return Slip("word", expected, typed, ours[0].features if ours else None, _closest(ours, mine).features, _closest(ours, mine).entry_id)
    if _alike(expected, typed):
        return Slip("form", expected, typed, ours[0].features if ours else None)
    return Slip("unknown", expected, typed)


def _meant(word: str, place: Place | None = None) -> tuple[words.Reading, ...]:
    """The readings of our own word worth considering: of the likeliest entry, and of any that is nearly as likely."""
    found = words.readings(word)
    if place:
        found = tuple(r for r in found if place.fits(r.features)) or found
    top: dict[str, float] = {}
    for r in found:
        top[r.entry_id] = max(top.get(r.entry_id, 0), r.score)
    best = max(top.values(), default=0)
    return tuple(r for r in found if top[r.entry_id] >= _CLEAR * best)


def compound_of(joined: str, word: str, last: str) -> bool:
    """nadIsamIpe of nadyAH and samIpe, rAjAjYayA of rAjYaH and AjYayA."""
    entries = (words.entry(r.entry_id) for r in _meant(word)[:1])
    stems = {s for e in entries if e and e.nominal for s in (e.nominal.stem, e.nominal.stem.removesuffix("n"))}
    return any(s.right == last and s.left in stems for i in range(1, len(joined)) for s in sandhi.splits(joined, i, "compound"))


def _bare_stem(ours: words.Reading, typed: str) -> bool:
    """mAtf, rAjan: the word as dictionaries list it, without an ending."""
    e = words.entry(ours.entry_id)
    return bool(e and e.nominal and typed == e.nominal.stem)


_LAST_MEMBERS = {"arTam", "vat"}                   # "for the sake of", "like"
_FIRST_MEMBERS = {"sva", "ati", "su", "mahA"}


def _compound(expected: str, typed: str, ours: tuple[words.Reading, ...]) -> bool:
    """nagaramaDye beside nagarasya maDye, svamAtrA beside mAtrA: a compound may say the same, and no home-made ending
    looks like a word of its own."""
    if typed.startswith(tuple(_FIRST_MEMBERS)):
        for i in range(2, 5):
            if any(s.right == expected and s.left in _FIRST_MEMBERS for s in sandhi.splits(typed, i, "compound")):
                return True
    e = words.entry(ours[0].entry_id) if ours else None
    stem = e.nominal.stem if e and e.nominal and e.pos != "pron" else ""
    if len(stem) < 3 or not typed.startswith(stem[:-1]):
        return False
    rest = (s.right for i in range(len(stem) - 1, min(len(stem) + 1, len(typed))) for s in sandhi.splits(typed, i, "compound") if s.left == stem)
    return any(r in _LAST_MEMBERS or len(r) > 3 and _a_noun(r) for r in rest)


def _a_noun(word: str) -> bool:
    found = words.readings(word)
    return bool(found) and found[0].score >= 0.5 and found[0].features.pos in ("n", "adj") and not found[0].features.krt


def _well_known(mine: tuple[words.Reading, ...]) -> bool:
    """Nouns in -ana can be made from any root, so that BojanaH reads as "eater": that is not what a learner means."""
    return any(r.score >= 0.5 and r.features.krt != "ana_noun" for r in mine)


def _other_derived(expected: str, typed: str, ours: tuple[words.Reading, ...], mine: tuple[words.Reading, ...]) -> Slip | None:
    """karoti for kArayati: the plain verb where someone is made to act, or the other way round."""
    if not ours or not mine or "causative" not in {ours[0].features.derived,
                                                   mine[0].features.derived} or ours[0].features.derived == mine[0].features.derived:
        return None
    a, b = words.entry(ours[0].entry_id), words.entry(mine[0].entry_id)
    if a and b and a.verb and b.verb and (a.verb.root, a.verb.prefixes) == (b.verb.root, b.verb.prefixes):
        return Slip("causative", expected, typed, ours[0].features, mine[0].features, mine[0].entry_id)
    return None


def _closest(ours: tuple[words.Reading, ...], mine: tuple[words.Reading, ...]) -> words.Reading:
    """Of the learner's word, the reading that stands in the same place as ours, if there is one: beside tava,
    BavataH is "yours" and not "the two are"."""
    places = {place(r.features) for r in ours}
    cells = {(f.case, f.number, f.person, f.lakara) for f in (r.features for r in ours)}
    same = (r for r in mine if place(r.features) in places)
    alike = (r for r in mine if r.score >= _LIKELY * mine[0].score and not r.features.krt
             and (r.features.case, r.features.number, r.features.person, r.features.lakara) in cells)
    return next(same, None) or next(alike, None) or mine[0]


def place(f: Features) -> tuple:
    """Where a form stands in its table, whatever the word."""
    return (f.gender, f.case, f.number, f.person, f.lakara, f.krt, f.voice or "active" if f.pos == "v" else None, f.pos == "ind")


def _wrong_verb_ending(expected: str, typed: str, ours: tuple[words.Reading, ...]) -> Slip | None:
    """The other set of endings (Soganti for Sogante), or a past without its augment (paWat for apaWat)."""
    for f in (r.features for r in ours if r.features.lakara):
        for a, b in _TO_PARASMAI:
            if f.pada != "P" and expected.endswith(a) and typed == expected[: -len(a)] + b:
                return Slip("pada", expected, typed, f)
            if f.pada != "A" and expected.endswith(b) and typed == expected[: -len(b)] + a:
                return Slip("pada", expected, typed, f)
        if f.lakara in ("lan", "lun") and expected == "a" + typed:
            return Slip("augment", expected, typed, f)
    return None


def _wrong_pattern(expected: str, typed: str, ours: tuple[words.Reading, ...], real: bool) -> Slip | None:
    """The ending of another gender, an ending put on the finished word (pitAsya), the present stem carried along
    (paSyitvA). `real`: the learner's form is a well-known word of its own, so it is no home-made one."""
    for r in ours:
        if not real and (other := _other_gender(r.entry_id, typed)):
            return Slip("gender", expected, typed, r.features, other)
        if not real and any(len(s) > 2 and typed.startswith(s) for s in _starts(r.entry_id)) and _distance(expected, typed) > 1:
            return Slip("form", expected, typed, r.features)
    return None


@lru_cache(maxsize=512)
def _other_gender_forms(entry_id: str) -> tuple[tuple[str, Features], ...]:
    e = words.entry(entry_id)
    if e is None or e.nominal is None or e.pos != "n" or len(e.nominal.genders) > 1:
        return ()
    if e.nominal.stem[-1] not in "aiu":
        return ()
    others = [g for g in ("m", "f", "n") if g not in e.nominal.genders]
    return words.declension(e.nominal.model_copy(update={"genders": others}))


def _other_gender(entry_id: str, typed: str) -> Features | None:
    return next((f for w, f in _other_gender_forms(entry_id) if w == typed), None)


@lru_cache(maxsize=512)
def _starts(entry_id: str) -> tuple[str, ...]:
    """How a home-made form of this word begins: its nominative, or the stem of its present."""
    e = words.entry(entry_id)
    if e is None:
        return ()
    if e.verb:
        now = words.permitted(entry_id, Features(pos="v", lakara="lat", person=3, number=1))
        return tuple(w[:-3] for w in now if w.endswith(("ati", "ate")))
    if e.nominal:
        return tuple(w.rstrip("Hm") for g in e.nominal.genders for w in words.permitted(entry_id, Features(pos=e.pos, gender=g, case=1, number=1)))
    return ()


# ------------------------------------------------------------------ letters

def _ending_lost(expected: str, typed: str) -> Kind | None:
    if expected == typed + "H":
        return "visarga"
    if expected == typed + "m":
        return "final-m"
    if typed == expected + "a" and expected[-1] not in "aAiIuUfFeEoOH":
        return "halant"
    return None


def _letters(expected: str, typed: str) -> Kind | None:
    a, b = fold(expected), fold(typed)
    if a.translate(_LENGTH) == b.translate(_LENGTH):
        return "length"
    if b == a + "H":
        return "visarga"
    if a.translate(_SIBILANT) == b.translate(_SIBILANT):
        return "sibilant"
    if a.replace("R", "n") == b.replace("R", "n"):
        return "natva"
    if a.translate(_BREATH) == b.translate(_BREATH) or a.translate(_ROOF) == b.translate(_ROOF):
        return "breath"
    if len(a) >= 4 and _distance(a, b) <= (1 if len(a) < 8 else 2):
        return "letters"
    return None


@lru_cache(maxsize=8192)
def _distance(a: str, b: str) -> int:
    """Letters to change, add or drop; two neighbours in the wrong order count once."""
    before, row = [], list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        older, before, row = before, row, [i]
        for j, y in enumerate(b, 1):
            best = min(before[j] + 1, row[-1] + 1, before[j - 1] + (x != y))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                best = min(best, older[j - 2] + 1)
            row.append(best)
    return row[-1]


def _alike(a: str, b: str) -> bool:
    """The same beginning, another end: rAjYA and rAjena, pItvA and pAtvA."""
    a, b = a.translate(_LENGTH), b.translate(_LENGTH)
    return a[:1] == b[:1] and difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6


# ------------------------------------------------------------------ forms

def _same_word(expected: str, typed: str, ours: tuple[words.Reading, ...], mine: tuple[words.Reading, ...],
               place: Place | None = None) -> Slip | None:
    """The slip between two forms of one word, taking the closest pair of readings."""
    best: tuple[tuple[float, ...], Slip] | None = None
    for a in ours:
        for b in mine:
            if a.entry_id != b.entry_id:
                continue
            kind, far = _difference(a, b, typed)
            if kind is None:
                continue
            key = (far, b.features.case == 8, bool(place) and a.features.case != place.cases[0], -a.score, -b.score)
            if best is None or key < best[0]:
                best = key, Slip(kind, expected, typed, a.features, b.features, b.entry_id)
    return best[1] if best else None


def _both_tell(f: Features, g: Features) -> bool:
    """agacCat and gataH both say what someone did; Agate in "when he had come" says it in no verb's place."""
    return f.case == g.case if bool(f.case) == bool(g.case) else (f.case or g.case) == 1


def _difference(a: words.Reading, b: words.Reading, typed: str) -> tuple[Kind | None, float]:
    f, g = a.features, b.features
    if bool(f.lakara) != bool(g.lakara) or f.krt != g.krt or f.lakara != g.lakara or f.derived != g.derived:
        past = (f.lakara in _PAST or f.krt in _PAST_KRT) and (g.lakara in _PAST or g.krt in _PAST_KRT)
        if past and f.derived == g.derived and (f.voice or "active") == (g.voice or "active") and f.number == g.number and _both_tell(f, g):
            return "past", 1.5
        same_place = f.number == g.number and (f.person == g.person if f.lakara and g.lakara else True)
        return ("time" if f.lakara and g.lakara else "shape"), 1.2 if same_place else 2.2
    changed: list[Kind] = [name for name in ("number", "case", "gender", "person", "voice")
                           if (getattr(f, name) or "") != (getattr(g, name) or "") and not (name == "voice" and None in (f.voice, g.voice))]
    if g.case == 8 and f.case != 8:
        return "vocative", 2.5
    if len(changed) == 1:
        return changed[0], 1.0
    if changed:
        return "ending", float(len(changed))
    statuses = dict(reversed(words.cell(b.entry_id, g)))
    if statuses.get(typed) in ("usual", "permitted"):
        return "variant", 0.0
    if f.pada != g.pada or statuses.get(typed) == "rare" or g.lakara:
        return "pada", 1.0
    return "form", 1.0

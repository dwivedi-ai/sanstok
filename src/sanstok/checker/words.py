"""A sentence as the checks see it: words with every reading that is worth considering, cut into clauses.

Two sets of readings are kept apart. `top` is what the reader chose; it decides where a check looks. `rs` holds every reading
that is not far-fetched; a mistake is reported only if none of them makes the words right.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Any

from .. import dictionary, reader
from ..contracts import Analysis, Reading, Sentence, Token, VerbSpec, Word
from ..text import sounds, to_slp1

_FAR_FETCHED = 0.06                                          # of the best score; true readings of real texts lie above it
_LEAST = 0.012
_KNOWN_NAME = 300
_IN_USE = 5
_USUAL_NOUN = 500                                            # uses in the corpus
PREDICATE = frozenset({"ta", "tavat", "tavya", "aniya", "ya_gerundive"})
PASSIVE_KRT = frozenset({"ta", "tavya", "aniya", "ya_gerundive"})
GERUNDIVE = frozenset({"tavya", "aniya", "ya_gerundive"})
MODIFIER_KRT = PREDICATE | {"at", "ana", "ya_passive", "syat", "syamana"}
_ANIMATE = frozenset({"people", "family", "animals", "names"})
ROUND = frozenset({"viMSati", "triMSat", "catvAriMSat", "paYcASat", "zazwi", "saptati", "aSIti", "navati", "Sata", "sahasra"})
_PERSONS = frozenset("""brAhmaRa kzatriya vESya SUdra rAjan nfpa BUpa nfpati BUpati deva devI bAlikA Bikzuka markawa sevaka dAsa sEnika vIra mantrin
    vEdya adhyApikA SikzikA Sikzaka CAtra CAtrA yoDa kfzIvala karmakara sajjana""".split())   # the dictionary files them under society or religion

POLITE = frozenset({"Bavat", "atraBavat", "tatraBavat"})
DEMONSTRATIVE = frozenset({"tad", "etad", "idam", "adas"})
RELATIVE = frozenset({"yad"})
COPULAS = frozenset({"as.v2", "BU.v1", "vft.v1", "vid.v4"})
SAYING = frozenset({"vad", "vac", "brU", "kaT", "BAz", "man", "cint", "jYA", "vid", "Sru", "pracC", "praC", "gad", "ah", "paS", "dfS", "smf", "iz", "lap", "AjYA"})
NEVER_FIRST = frozenset({"ca", "vA", "tu", "hi", "cet"})
AFTER_ITS_WORD = NEVER_FIRST | {"iti", "sma", "Kalu", "kila", "eva", "iva", "api"}
SUBORDINATE = frozenset({"yadi", "yadA", "yatra", "yaTA", "yAvat", "yadyapi", "yataH", "yena", "yasmAt", "yat"})
OPENING = SUBORDINATE | {"tarhi", "tadA", "taTA", "tAvat", "taTApi", "tataH", "ataH", "tasmAt", "kintu", "kiMtu", "parantu", "paraMtu",
                         "aTa", "aTavA", "anyaTA", "kiYca", "kiM", "tatra"}


@dataclass(frozen=True, slots=True)
class R:
    """One thing a word can be."""
    lemma: str
    entry: str
    pos: str
    gender: str
    case: int
    number: int
    person: int
    lakara: str
    voice: str
    pada: str
    krt: str
    derived: str
    degree: str
    score: float
    source: str
    verb: VerbSpec | None = field(compare=False)
    members: int

    @property
    def finite(self) -> bool:
        return bool(self.lakara)

    @property
    def nominal(self) -> bool:
        return bool(self.case)

    @property
    def cell(self) -> tuple[str, int, int]:
        return self.gender, self.case, self.number


def _reading(a: Analysis) -> R:
    f = a.features
    pos = f.pos
    return R(a.lemma.slp1, a.entry_id or "", pos, f.gender or "", f.case or 0, f.number or 0, f.person or 0, f.lakara or "",
             (f.voice or "active") if f.lakara else "", f.pada or "", f.krt or "", f.derived, f.degree, a.score, a.source, a.verb, len(a.members))


def plausible(analyses: Iterable[Analysis]) -> tuple[R, ...]:
    """The readings that count, best first."""
    rs = sorted((_reading(a) for a in analyses), key=lambda r: -r.score)
    if not rs:
        return ()
    if any(r.lemma in ("asmad", "yuzmad") and r.pos == "pron" for r in rs[:1]):
        return tuple(r for r in rs if r.pos == "pron" or r.pos == "ind")
    line = max(_LEAST, _FAR_FETCHED * rs[0].score)
    verbs = {(r.entry, r.voice) for r in rs if r.score >= line and r.finite}
    kept = [r for r in rs if r.score >= line or r.finite and (r.entry, "passive") in verbs]   # mriyate: "dies", never only "is died"
    out: list[R] = []
    seen = set()
    for r in kept or rs[:1]:
        key = (r.lemma, r.entry, r.cell, r.person, r.lakara, r.voice, r.krt, r.derived)
        if key not in seen:
            seen.add(key)
            out.append(r)
    cells = {r.cell for r in out}
    return (*out, *(t for r in out if r.source == "kosha" and r.gender == "n" and r.case in (1, 2) for t in [replace(r, case=3 - r.case)] if t.cell not in cells))   # puzpAni, seen in one case only


@lru_cache(maxsize=20_000)
def readings(slp1: str) -> tuple[R, ...]:
    return plausible(reader.analyse(slp1))


@lru_cache(maxsize=20_000)
def every_reading_of(slp1: str) -> tuple[R, ...]:
    """Every reading that the grammar allows for a word in use, however unlikely the reader finds it."""
    return tuple(r for r in map(_reading, reader.analyse(slp1)) if r.source == "forms" and entry_count(r.entry) >= _IN_USE)


@lru_cache(maxsize=20_000)
def _topics(entry: str) -> frozenset[str]:
    found = dictionary.get(entry) if entry else None
    return frozenset(found.topics) if found else frozenset()


@lru_cache(maxsize=20_000)
def entry_genders(entry: str) -> tuple[str, ...]:
    found = dictionary.get(entry) if entry else None
    return tuple(found.nominal.genders) if found and found.nominal else ()


@lru_cache(maxsize=20_000)
def entry_count(entry: str) -> int:
    found = dictionary.get(entry) if entry else None
    return found.count if found else 0


@dataclass(slots=True)
class W:
    """One word of the sentence."""
    i: int
    start: int
    end: int
    text: str                                                # as it stands alone, SLP1
    surface: str                                             # as written
    top: R | None
    rs: tuple[R, ...]
    breaks: bool = False                                     # a comma, dash, quotation mark ... follows
    called: bool = False                                     # marked as an address: he raama, or a comma after it
    kind: str = "word"
    presumed: bool = False                                   # taken as the verb only because there is no other
    hidden: tuple[R, ...] = ()                               # readings only if sandhi has taken a visarga off

    @property
    def known(self) -> bool:
        return self.top is not None and self.top.source != "guess"

    @property
    def lemma(self) -> str:
        return self.top.lemma if self.top else ""

    def any(self, test: Callable[[R], Any]) -> bool:
        return any(test(r) for r in self.rs)

    def all(self, test: Callable[[R], Any]) -> bool:
        return bool(self.rs) and all(test(r) for r in self.rs)

    def first(self, test: Callable[[R], Any]) -> R | None:
        return next((r for r in self.rs if test(r)), None)

    # ---------------------------------------------------------------- what it is

    @property
    def is_finite(self) -> bool:
        return self.top is not None and self.top.finite

    @property
    def is_nominal(self) -> bool:
        return self.top is not None and self.top.nominal

    @property
    def indeclinable(self) -> bool:
        return self.top is not None and not self.top.finite and not self.top.nominal

    @property
    def cases(self) -> frozenset[int]:
        """Cases it can be in. A vocative counts only where somebody may be called."""
        return frozenset(r.case for r in self.rs if r.nominal and (r.case != 8 or self.called))

    def cells(self, case: int | None = None) -> set[tuple[str, int, int]]:
        return {r.cell for r in self.rs if r.nominal and (case is None or r.case == case) and (r.case != 8 or self.called)}

    def only(self, case: int) -> bool:
        """Nothing but this case."""
        return self.is_nominal and self.cases == {case} and not self.any(lambda r: r.finite and r.score > 0.05)

    def mainly(self, case: int) -> bool:
        """This case is among its likely readings."""
        return self.any(lambda r: r.case == case and r.score > 0.4 * max(x.score for x in self.rs))

    @property
    def best_case(self) -> int:
        return max(self.rs, key=lambda r: (r.score, r.case == 1)).case if self.rs else 0

    @property
    def likely(self) -> set[int]:
        """`cases` without the unlikely ones, for questions."""
        return {case for case in self.cases if self.mainly(case)}

    @property
    def personal(self) -> bool:
        return self.is_nominal and self.lemma in ("asmad", "yuzmad")

    @property
    def polite(self) -> bool:
        return self.is_nominal and self.top.lemma in POLITE

    @property
    def pronoun(self) -> bool:
        return self.is_nominal and self.top.pos == "pron"

    @property
    def modifier(self) -> bool:
        """It describes something else: an adjective, a participle, a number; and no reading as a noun comes near."""
        if not self.is_nominal:
            return False
        describes = [r for r in self.rs if r.nominal and is_modifier(r)]
        if not describes:
            return False
        common = max(entry_count(r.entry) for r in describes)
        names = [r.score for r in self.rs if r.nominal and not is_modifier(r) and entry_count(r.entry) > 0.1 * common]
        return max(names, default=0) < 0.35 * max(r.score for r in describes)

    @property
    def noun(self) -> bool:
        """It names something, and nothing says that it could be an adjective instead."""
        if not self.is_nominal:
            return False
        if self.top.pos in ("pron", "num"):
            return False
        names = [r for r in self.rs if r.nominal and r.entry and not r.krt and r.pos in ("n", "name")]
        common = max((entry_count(r.entry) for r in names), default=0)
        if common >= _USUAL_NOUN and names[0].score >= max(r.score for r in self.rs if r.nominal):
            return True                                      # kAryam, "a task", before "to be done"
        best = max(r.score for r in self.rs if r.nominal)
        rare = {r.entry for r in self.rs if r.pos == "adj" and not r.krt and entry_count(r.entry) < 0.1 * common}
        return not any(is_modifier(r) and r.score > 0.35 * best and r.entry not in rare for r in self.rs if r.nominal)

    @property
    def rather_noun(self) -> bool:
        """Its best reading is a noun of the dictionary, though it could describe something: dugDam."""
        named = max((r.score for r in self.rs if r.nominal and r.pos == "n" and not r.krt), default=0)
        return self.noun or named > max((r.score for r in self.rs if r.nominal and is_modifier(r)), default=0)

    @property
    def substantive(self) -> bool:
        """It can name something."""
        return self.any(lambda r: r.nominal and not is_modifier(r) and r.pos not in ("pron", "num"))

    @property
    def animate(self) -> bool | None:
        """A person or an animal. None: we do not know."""
        if self.top is None:
            return None
        if self.top.lemma in ("asmad", "yuzmad") or self.top.lemma in POLITE or self.top.pos == "name":
            return True
        if self.top.pos == "pron":
            return None
        if self.top.lemma in _PERSONS and self.top.gender != "n":
            return True
        for r in self.rs[:4]:
            if r.pos == "name" and entry_count(r.entry) > _KNOWN_NAME:
                return True
            if (found := _topics(r.entry)) and not is_modifier(r) and not r.krt:
                return bool(found & _ANIMATE)
        return None

    def topics(self) -> frozenset[str]:
        return frozenset(t for r in self.rs[:3] for t in _topics(r.entry))


def is_modifier(r: R) -> bool:
    if r.krt:
        return r.krt in MODIFIER_KRT
    return r.pos == "adj" or (r.pos == "num" and r.lemma in ("eka", "dvi", "tri", "catur"))


@dataclass(slots=True)
class Clause:
    """Words that belong to one verb, as far as that can be told."""
    words: list[W]
    verb: W | None                                           # its finite verb
    alone: bool                                              # its borders are the sentence or a punctuation mark
    verbs: int = 0

    def __iter__(self) -> Iterator[W]:
        return iter(self.words)

    def __len__(self) -> int:
        return len(self.words)

    def has(self, *texts: str) -> bool:
        return any(w.text in texts for w in self.words)

    def find(self, *texts: str) -> W | None:
        return next((w for w in self.words if w.text in texts), None)

    def at(self, w: W) -> int:
        return next(k for k, x in enumerate(self.words) if x is w)

    def next(self, w: W, step: int = 1) -> W | None:
        k = self.at(w) + step
        return self.words[k] if 0 <= k < len(self.words) else None

    @property
    def nominatives(self) -> list[W]:
        """Words that can be nominative."""
        return [w for w in self.words if w is not self.verb and 1 in w.cases]

    @property
    def strict(self) -> list[W]:
        """Words that can be nothing else."""
        return [w for w in self.words if w is not self.verb and w.only(1)]

    @property
    def joined(self) -> bool:
        """Something in it is linked by and, or, also: several subjects are possible."""
        return self.several or self.has("saha")

    @property
    def several(self) -> bool:
        """The same without "together with", which leaves the number of the verb alone."""
        also = sum(w.text == "api" for w in self.words)      # rAmaH api: "Rama too" is still one
        return self.has("ca", "vA", "uBO", "uta", "aTavA") or also > 1 or also == 1 and self._two_subjects

    @property
    def _two_subjects(self) -> bool:
        ones = [w for w in self.nominatives if w.noun or w.pronoun]
        return any(not a.cells(1) & b.cells(1) for a in ones for b in ones)

    @property
    def listed(self) -> bool:
        """Things are named side by side, so that a describing word may match only one of them."""
        return self.has("ca", "vA", "uta", "aTavA", "uBO")

    @property
    def nonfinite(self) -> list[W]:
        """Words that may take an object of their own."""
        def lexical(w: W) -> float:                          # Dana, a thing, rather than "putting"
            return max((r.score for r in w.rs if r.pos == "n" and not r.krt), default=0) if w.top.pos == "n" and not w.top.krt else 0

        return [w for w in self.words if w.top is not None and not w.pronoun and not (w.top.krt == "ta" and any(r.pos == "name" for r in w.rs)) and w.any(lambda r: r.score > 0.15 * w.top.score and r.score >= lexical(w) and r.krt in ("tva", "ya_absolutive", "tum", "at", "ana", "tavat", "syat", "syamana", "ta", "ana_noun", "tr", "in_agent"))
                and w is not self.verb]


@dataclass(slots=True)
class S:
    """One sentence."""
    text: str                                                # the whole paragraph
    script: str
    start: int
    end: int
    words: list[W]
    clauses: list[Clause] = field(default_factory=list)
    certain: bool = True
    closed: bool = False                                     # a danda or full stop follows
    asks: bool = False                                       # a question mark follows
    context: "S | None" = None                               # the sentence before

    @property
    def simple(self) -> bool:
        return len(self.clauses) == 1

    def typed(self) -> str:
        return self.text[self.start : self.end]

    def has(self, *texts: str) -> bool:
        return any(w.text in texts for w in self.words)


_CALLS = frozenset({"he", "BoH", "Bo", "re", "are", "ayi", "aye", "aho", "hanta"})


def _words(text: str, script: str, sentence: Sentence, tokens: list[Token]) -> list[W]:
    marks = [t for t in tokens if t.kind in ("punct", "other") and sentence.start <= t.start < sentence.end]
    others: dict[tuple[int, int], list[Word]] = {}
    for way in sentence.alternatives:
        for w in way:
            others.setdefault((w.start, w.end), []).append(w)
    out = []
    for w in sentence.words:
        own = plausible(w.analyses)
        extra: list[R] = []
        hidden = _before_sandhi(w, sentence, script)
        for other in others.get((w.start, w.end), []):
            if other.text.slp1 != w.text.slp1:
                (hidden if other.text.slp1 == w.text.slp1 + "H" else extra).extend(plausible(other.analyses))
        top = _reading(w.analyses[w.chosen]) if w.analyses else None
        out.append(W(i=len(out), start=w.start, end=w.end, text=w.text.slp1, surface=w.surface, top=top,
                     rs=_merged(top, own, [*extra, *hidden]), hidden=tuple(r for r in hidden if r not in own and r not in extra)))
        out[-1].top = _likelier(out[-1])
    _one_verb(out)
    for n, w in enumerate(out):
        if not w.text or not w.text[0].isalpha():
            w.kind = "digit" if any(c.isdigit() for c in w.text) else "foreign"
        after = out[n + 1].start if n + 1 < len(out) else sentence.end
        w.breaks = n + 1 < len(out) and any(w.end <= m.start < after and m.text not in ("-", "‐", "’", "'") for m in marks)
    _find_calls(out, marks)
    _find_verb(out)
    return out


def _one_verb(words: list[W]) -> None:
    """DenuM vfkze baDnAti: beside a certain verb, vfkze is the tree and not a rare verb form."""
    verbs = [w for w in words if w.is_finite]
    if len(verbs) < 2 or all(any(r.nominal and r.score > 0.3 * w.top.score for r in w.rs) for w in verbs):
        return
    for w in verbs:
        noun = max((r for r in w.rs if r.nominal and r.pos == "n" and not r.krt), key=lambda r: r.score, default=None)
        if noun and noun.score > 0.6 * w.top.score and entry_count(noun.entry) > entry_count(w.top.entry):
            w.top = noun


def _likelier(w: W) -> R | None:
    """pIyante: "are drunk" and not "they swell"; the reader sometimes keeps the rarer verb."""
    if w.top is None or not w.top.finite:
        return w.top
    best = max((r for r in w.rs if r.finite), key=lambda r: r.score, default=w.top)
    return best if best.score > 1.8 * w.top.score and entry_count(best.entry) > entry_count(w.top.entry) else w.top


def _find_verb(words: list[W]) -> None:
    """KagAH vfkze upaviSati: "when sitting" needs a main verb beside it, and there is none; so it is the verb itself."""
    if any(w.is_finite or w.modifier and w.top.krt in PREDICATE and 1 in w.cases for w in words):
        return
    subjects = [w for w in words if not w.modifier and (w.only(1) or w.noun and w.animate and w.best_case == 1)]
    for w in words:
        if w.top is None or w.top.krt != "at":
            continue
        finite = w.first(lambda r: r.finite)
        if finite and w.top.case == 7 and finite.score >= w.top.score:
            w.top = finite
        elif w is words[-1] and subjects and not any(w.cells(1) & x.cells(1) for x in subjects):   # KagaH ... upaviSanti
            finite = finite or next((r for r in readings(w.text) if r.finite), None)
            if finite:
                w.presumed, w.top, w.rs = True, finite, (finite, *(r for r in w.rs if r != finite))


def _merged(top: R | None, own: tuple[R, ...], extra: list[R]) -> tuple[R, ...]:
    return tuple(dict.fromkeys((*((top,) if top else ()), *own, *extra)))


def _before_sandhi(w: Word, sentence: Sentence, script: str) -> list[R]:
    """baalaa gacchanti may be baalaaH gacchanti: a visarga after aa disappears before a voiced sound."""
    if w.index + 1 >= len(sentence.words):
        return []
    following = sentence.words[w.index + 1].text.slp1
    if not following or following[0] in sounds.VOICELESS:
        return []
    word = w.text.slp1
    if word.endswith("AH") and to_slp1(w.surface, script).endswith("A"):
        return list(readings(word[:-1]))
    if word.endswith("A") and w.surface and to_slp1(w.surface, script).endswith("A") and len(word) > 2:
        return [r for r in readings(word + "H") if r.source == "forms" and r.nominal and not r.members and r.entry]
    return []


def _find_calls(words: list[W], marks: list[Token]) -> None:
    """Where a vocative is likely: after he, bhoH; before a comma or a mark; in a sentence that speaks to somebody."""
    speaks = any(w.any(lambda r: r.finite and (r.person == 2 or r.lakara == "lot")) and w.is_finite or w.lemma == "yuzmad" or w.polite for w in words)
    for n, w in enumerate(words):
        before = words[n - 1] if n else None
        shouted = any(m.text in ("!", ",") and m.start - w.end in (0, 1) for m in marks)
        w.called = not w.polite and (bool(before and before.text in _CALLS) or shouted or speaks and w.any(lambda r: r.case == 8))


def sentences(reading: Reading) -> list[S]:
    out: list[S] = []
    for one in reading.sentences:
        words = _words(reading.text, reading.script, one, reading.tokens)
        if not words:
            continue
        closing = reading.text[words[-1].end : one.end + 2].strip()
        s = S(reading.text, reading.script, one.start, one.end, words, certain=one.certain, context=out[-1] if out else None)
        s.closed = any(c in closing for c in "।॥.|?!")
        s.asks = "?" in reading.text[one.start : one.end + 1]
        s.clauses = clauses(words)
        out.append(s)
    return out


def with_every_reading(s: S) -> S:
    words = [every_reading(w) for w in s.words]
    return replace(s, words=words, clauses=clauses(words))


def with_participles(s: S) -> list[S]:
    """bAlikA patanti PalAni paSyati: beside another verb, patanti can be "falling", said of the fruits. The sentence read so."""
    verbs = [w for w in s.words if w.is_finite]
    if len(verbs) < 2:
        return []
    instead = {w.i: x for w in verbs if (x := _as_participle(s, w))}
    ways = [{i} for i in instead]
    if 1 < len(instead) < len(verbs):
        ways.append(set(instead))
    out = []
    for way in ways:
        words = [instead[w.i] if w.i in way else w for w in s.words]
        out.append(replace(s, words=words, clauses=clauses(words)))
    return out


def _as_participle(s: S, w: W) -> W | None:
    rs = tuple(r for r in every_reading_of(w.text) if r.krt == "at" and r.case not in (0, 8))
    near = [x for k in (1, 2, -1, -2) if 0 <= w.i + k < len(s.words) and (x := s.words[w.i + k]).known and (x.noun or x.pronoun or x.personal)]
    fits = tuple(r for r in rs if any((y[0] in ("", r.gender)) and y[1:] == (r.case, r.number) for x in near for y in every_reading(x).cells()))
    return replace(w, rs=fits, top=fits[0], presumed=False) if fits else None


def every_reading(w: W) -> W:
    """Pronouns and little words keep their reading: nobody takes saH for anything but "he"."""
    if w.pronoun or w.personal or w.indeclinable:
        return w
    return replace(w, rs=(*w.rs, *(r for r in every_reading_of(w.text) if r not in w.rs)))


def as_written(s: S) -> S:
    """The sentence of somebody who writes every word apart: no visarga has been lost at the end of a word."""
    words = [replace(w, rs=tuple(r for r in w.rs if r not in w.hidden)) for w in s.words]
    return replace(s, words=words, clauses=clauses(words))


# ------------------------------------------------------------------ clauses

def clauses(words: list[W]) -> list[Clause]:
    pieces: list[list[W]] = [[]]
    for w in words:
        pieces[-1].append(w)
        if (w.breaks and not _is_call(pieces[-1])) or w.text == "iti":
            pieces.append([])
    out: list[Clause] = []
    pieces = [p for p in pieces if p]
    for piece in pieces:
        cut = _by_verbs(piece)
        for part in cut:
            verbs = [w for w in part if w.is_finite]
            out.append(Clause(part, verbs[-1] if verbs else None, alone=len(cut) == 1, verbs=len(verbs)))
    return out


def _is_call(piece: list[W]) -> bool:
    """`raama, tvam aagaccha`: the name called belongs to the clause."""
    return len(piece) <= 2 and piece[-1].any(lambda r: r.case == 8)


def _by_verbs(piece: list[W]) -> list[list[W]]:
    """A stretch with several predicates is cut before a linking word, else after each verb."""
    if sum(w.is_finite for w in piece) + sum(w.text in OPENING for w in piece[1:]) < 1:
        return [piece]
    out: list[list[W]] = [[]]
    for n, w in enumerate(piece):
        if out[-1] and w.text in OPENING and w.text not in ("tatra", "kiM") and any(_predicate(x) for x in out[-1]) and any(_predicate(x) for x in piece[n:]):
            out.append([])
        elif out[-1] and any(x.is_finite for x in out[-1]) and w.text not in AFTER_ITS_WORD and any(x.is_finite for x in piece[n:]):
            out.append([])
        out[-1].append(w)
    return out


def _predicate(w: W) -> bool:
    return w.is_finite or w.any(lambda r: r.case == 1)


# ------------------------------------------------------------------ words that belong together

def bare_stem(w: W) -> bool:
    """muni for muniH: read as a neuter, but the dictionary has the word only as a man, a woman or a thing of another gender."""
    if not w.text.endswith(("i", "u")) or w.text != w.lemma:
        return False
    genders = {g for e in dictionary.by_lemma(w.text) if e.nominal and e.pos == "n" for g in e.nominal.genders}
    return bool(genders) and "n" not in genders


def agree(a: W, b: W) -> bool:
    """Some reading of one agrees with some reading of the other."""
    for x in a.cells():
        for y in b.cells():
            if x[1:] == y[1:] and (not x[0] or not y[0] or x[0] == y[0]):
                return True
    return False


def phrase(c: Clause, w: W) -> list[W]:
    """A noun with the adjectives and pronouns right before it that agree with it."""
    out = [w]
    k = c.at(w) - 1
    while k >= 0 and (c.words[k].modifier or c.words[k].pronoun and not c.words[k].personal) and c.words[k].cells() & w.cells():
        out.insert(0, c.words[k])
        k -= 1
    return out

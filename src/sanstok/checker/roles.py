"""What does each word do here? The rule behind most slips of a learner, asked of short, plain sentences.

In "saH pustakaM paWati" every word has a task: one is the doer, one what is read. The program gives each word of a short sentence
its best task, in every way its forms allow, and adds up what must be assumed: a doer who is not named, a second nominative
that says nothing about the first, an accusative that the verb has no place for. If even the best way assumes too much, the
word that costs most is asked about. Long sentences, verse, quotations and unknown words are left alone, for there a word often has
a task that the program does not see. A question only, never an error.

What it cannot see: a slip that makes another right sentence (vfkzasya puzpARi patanti, "the flowers of the tree fall").
The costs are judgements, set on made-up sentences; the word lists only say when to keep silent or what to offer first.

Sources: the frames of verbs and small words (library), rule cards case.role, case.1-8, agree.verb-subject, agree.pred-noun.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from itertools import product
from math import prod

from .. import dictionary, library
from .finding import Finding, Repair, one
from .government import needs_object, object_kind, root
from .morph import conjugate, reform
from .say import bi, explained, with_words
from .words import COPULAS, GERUNDIVE, PASSIVE_KRT, PREDICATE, Clause, R, S, W, entry_count, every_reading_of, is_modifier

_LONGEST = 9
_WAYS = 6_000
_ENOUGH = 2.0                                                # assumptions a teacher would not make first

_CLOSED = frozenset({"SaraRam", "iti", "iva", "vA", "aTavA", "uta", "yaTA", "cet", "yadi", "nAma", "alam", "Dik", "namaH", "svasti", "tulyam", "yat", "yadA", "yatra"})
_OF_IT = frozenset({"upari", "aDaH", "purataH", "pfzWataH", "samIpam", "samIpe", "maDye", "agre", "kfte", "paScAt", "aDastAt", "purastAt", "tIre", "tawe", "kUle", "pArSve", "antike", "dvAre", "mUle"})
_ONE_OF_US = frozenset({"asmad", "yuzmad"})
_TAKING = frozenset({"nI", "hf", "grah", "laB", "Ap", "dA", "krI", "pat", "gam"})
_VERDICTS = frozenset({"Sreyas", "vara", "Sakya", "yukta", "ucita", "satya", "priya", "hita", "sADu", "durlaBa", "suKa", "duHKa", "anitya", "nitya", "sAra", "Badra", "sundara", "karaRIya"})
_GOT = frozenset({"Ap", "laB", "jYA", "dfS", "Sru"})
_FEARING = frozenset({"BI", "tras", "vij", "jugups", "Sank"})
_WITH_OBJECT = frozenset({"tva", "ya_absolutive", "tum", "at", "ana", "tavat", "ta", "syat", "syamana"})
_THINGS = frozenset({"things", "food", "water", "nature", "places", "home", "dress", "language"})
_FORCES = frozenset({"nature", "water", "light", "time", "motion", "travel", "body", "feelings", "virtue", "faults", "life", "death", "change", "modern"})
_DONE_BY_PEOPLE = frozenset({"wish", "knowing", "speech", "learning", "food", "thinking", "memory"})
_OF_MIND = frozenset({"knowing", "thinking", "memory", "senses"})


@dataclass(frozen=True, slots=True)
class _Way:
    """One reading of a word, and how far-fetched it is."""
    kind: str                                                # noun, adj, pron, me, num, free
    gender: str
    case: int
    number: int
    cost: float
    r: R


@dataclass(slots=True)
class _Scene:
    """What does not change while the readings of the words are tried."""
    s: S
    c: Clause
    v: W | None
    words: list[W]
    slots: set[tuple[int, int]] = field(default_factory=set)
    passive: bool = False
    copula: bool = True
    room: int = 0                                            # accusatives that the verb and its helpers have a place for
    takes: dict[int, str] = field(default_factory=dict)      # oblique cases in its frames, and their role
    wants_object: bool = False
    joined: bool = False
    several: bool = False
    two: bool = False                                        # the verb speaks of two
    where_only: bool = False                                 # a verb of staying: "where" is asked, "where to" is not


@dataclass(frozen=True, slots=True)
class _Oddity:
    cost: float
    at: W
    way: _Way
    why: str
    other: W | None = None


def check(s: S, joined: bool = False) -> Iterator[Finding]:
    """`joined`: the writer uses sandhi, so mAtA may stand for mAtAH."""
    scene = _scene(s, joined)
    if scene is None:
        return
    ways = [_ways(scene, w) for w in scene.words]
    if not all(ways) or prod(map(len, ways)) > _WAYS:
        return
    best: tuple[tuple[float, bool, bool], _Oddity] | None = None
    for chosen in product(*ways):
        for odd in _tellings(scene, chosen):
            total = sum(o.cost for o in odd)
            if total < _ENOUGH:
                return
            worst = max(odd, key=lambda o: (o.why in _RULES, o.cost))
            rank = total, worst.why == "second" and any(w.any(lambda r: r.gender == "n" and r.case == 2) for w in (worst.at, worst.other) if w), worst.way.case != 1       # sUcIM vastram: sooner two objects
            if worst.why in _RULES and (best is None or rank < best[0]):
                best = rank, worst
    if best:
        yield _ask(scene, best[1])


# ------------------------------------------------------------------ the sentences it is for

def _scene(s: S, joined: bool) -> _Scene | None:
    if not s.simple or not 2 <= len(s.words) <= _LONGEST or s.has(*_CLOSED) or any(w.breaks or not w.known or w.kind != "word" or w.lemma == "yad" for w in s.words):
        return None
    c = s.clauses[0]
    v = c.verb
    if c.verbs > 1 or v is not None and (v.presumed or v.top.derived not in ("", "causative")) or _table(c):
        return None
    if v is None:
        v = _hidden_verb(c)
    words = [w for w in c if (v is None or w.i != v.i) and w.is_nominal]
    predicates = [w for w in words if w.top.krt in ("ta", "tavat") and 1 in w.cases]
    if v is None and not predicates and sum(w.best_case == 1 and w.noun for w in words) > 1:
        return None                                          # a list, a heading, "A is B" without "is"
    scene = _Scene(s, c, v, words, joined=joined, several=c.has("ca", "uBO") or sum(w.text == "api" for w in c) > 1)
    verbs = [r for r in v.rs if r.finite and r.score >= 0.5 * v.top.score] if v is not None else []
    if v is not None:
        scene.slots = {(r.person, r.number) for r in v.rs if r.finite}
        scene.two = any(n == 2 for _, n in scene.slots)
        scene.passive = any(r.voice == "passive" for r in verbs)
        scene.copula = v.top.entry in COPULAS or scene.passive
    scene.room = max((_room(r) + (r.derived == "causative") - (r.voice == "passive") for r in verbs), default=0) + sum(_room_of_word(w) for w in c if v is None or w.i != v.i)
    scene.wants_object = bool(verbs) and not scene.passive and all(needs_object(r) for r in verbs)
    for r in [*verbs, *(r for w in predicates for r in w.rs if r.krt)]:
        for one_set in library.frame_sets(r.entry) if r.entry else ():
            for f in one_set.frames:
                scene.where_only |= f.role == "place" and f.required and 2 not in f.cases and r in verbs
                scene.takes.update({case: f.role for case in f.cases if case > 2 and case not in scene.takes})
    return scene


def _table(c: Clause) -> bool:
    """rAmaH rAmO rAmAH: one noun several times."""
    lemmas = [{r.lemma for r in w.rs if r.nominal} for w in c if w.noun]
    return any(a & b for i, a in enumerate(lemmas) for b in lemmas[:i])


def _hidden_verb(c: Clause) -> W | None:
    """saH mArgaM paSyataH: read as "of one who sees", but then the sentence has no verb at all."""
    if any(w.top is not None and w.top.krt in PREDICATE and 1 in w.cases for w in c):
        return None
    last = c.words[-1]
    finite = last.first(lambda r: r.finite) or next((r for r in every_reading_of(last.text) if r.finite), None) if last.top is not None and last.top.krt == "at" else None
    return replace(last, top=finite, rs=(finite,)) if finite else None


def _room(r: R) -> int:
    """Accusatives beside this verb. "How long, how far" is not counted here: words of time are free anyway."""
    sets = library.frame_sets(r.entry) if r.entry else ()
    room = max((len({f.role for f in one_set.frames if 2 in f.cases and f.role != "other"}) for one_set in sets), default=1)
    return room if any(one_set.basis == "listed" for one_set in sets) else max(room, 1)                # a default frame is only a guess


def _room_of_word(w: W) -> int:
    if w.lemma.endswith("su") and w.modifier:                # jijYAsu, "wishing to know"
        return 1
    active = [r for r in w.rs if r.krt in _WITH_OBJECT and r.score >= 0.3 * w.top.score] if w.top is not None else []
    return max((max(1, _room(r)) for r in active if object_kind(r) != "no" and (r.krt != "ta" or object_kind(r) != "yes" or root(r) in ("gam", "Ap", "SyE", "ruh", "sTA", "yA", "i", "viS"))), default=0)


def _ways(e: _Scene, w: W) -> list[_Way]:
    """Its readings, the likely ones first, each cell once."""
    top = max((r.score for r in w.rs), default=0) or 1
    counts = {kind: max((entry_count(r.entry) for r in w.rs if r.nominal and not r.krt and _kind(r) == kind), default=0) for kind in ("noun", "adj")}
    out: dict[tuple[str, str, int, int], _Way] = {("free", "", 0, 0): _NOTHING} if w.text in ("kim", "kiM") else {}     # kiM tvaM paWasi?
    for r in sorted((*w.rs, *_more(e, w)), key=lambda r: -r.score):
        share = 1.0 if r == w.top else r.score / top         # what the reader chose fits the sentence, though it may be rare
        if share < 0.03 or r.finite or r.nominal and r.case == 8 and not w.called or w.pronoun and r.nominal and r.pos != "pron":
            continue
        kind = _kind(r) if r.nominal else "free"
        cost = 0.0 if share >= 0.35 else 1.0 if share >= 0.12 else 1.5
        if kind == "noun" and counts["noun"] < 0.2 * counts["adj"] and (share < 0.9 or any(x.lemma == r.lemma and _kind(x) == "adj" for x in w.rs)):
            cost += 1 if counts["noun"] > 0.05 * counts["adj"] else 2                # kaWinaH as "a hard thing"
        elif r.gender == "f" and r.lemma.endswith("aka") and r != w.top:
            cost += 2                                        # bAlakAH as "girls", who are bAlikAH
        elif r.nominal and not r.krt and entry_count(r.entry) < 0.05 * max(counts.values()):
            cost += 1 if entry_count(r.entry) else 2         # mAtA as the plural of a rare word mAta
        elif kind == "adj" and w.noun:
            cost += 0.5 if counts["adj"] > 0.2 * counts["noun"] else 2                # guruH "heavy"; but putrI as "having sons"
        elif r in w.hidden and not e.joined:
            cost += 2                                        # mAtA for mAtAH
        elif r.lemma in _ONE_OF_US and w.i == 0 and w.text in _LEANING:
            cost += 2                                        # te bAlakaH ..., "your boy", cannot open a sentence
        key = (kind, r.gender if r.nominal else "", r.case if r.nominal else 0, r.number if r.nominal else 0)
        if key not in out or out[key].cost > cost:
            out[key] = _Way(*key, cost, r)
    for key, way in list(out.items()):                       # PalAni: nominative and accusative are one form
        twin = out.get((way.kind, "n", 3 - way.case, way.number)) if way.gender == "n" and way.case in (1, 2) else None
        if twin and twin.cost < way.cost:
            out[key] = replace(way, cost=twin.cost)
    return sorted(out.values(), key=lambda way: way.cost)


_SCORES = ("viMSati", "triMSat", "catvAriMSat", "paYcASat", "zazwi", "saptati", "aSIti", "navati", "Sata", "sahasra", "lakza", "kowi")
_HOW_LONG = ("rAtra", "kAla", "mAsa", "dina", "divasa", "varza", "arTa", "ArTa")
_REASONS = frozenset({"hetu", "kAraRa", "nimitta", "prayojana"})                # kasya hetoH, kena hetunA, ko hetuH: every case (2.3.27)
_ALWAYS_MANY = frozenset({"prARa", "asu", "dAra", "ap", "sikatA", "varzA", "gfha", "samA"})
_LEANING = frozenset({"te", "me", "naH", "vaH", "nO", "vAm", "mA", "tvA"})


def _more(e: _Scene, w: W) -> Iterator[R]:
    """Two things are rare in books, so the reader leaves out te, "those two girls", and mitre, "two friends"."""
    if w.pronoun or e.two:
        for r in every_reading_of(w.text):
            if r not in w.rs and r.nominal and (r.lemma in {x.lemma for x in w.rs} if w.pronoun else r.number == 2 and r.case in (1, 2)):
                yield replace(r, score=0.2 * max(x.score for x in w.rs))


def _kind(r: R) -> str:
    if r.lemma in _ONE_OF_US:
        return "me"
    if r.pos in ("pron", "num"):
        return r.pos
    if r.lemma.endswith(_SCORES):
        return "free"                                        # viMSatiH bAlakAH: twenty stays singular
    return "adj" if is_modifier(r) else "noun"


# ------------------------------------------------------------------ telling the sentence in one way

def _tellings(e: _Scene, chosen: tuple[_Way, ...]) -> Iterator[list[_Oddity]]:
    """The same readings with each possible doer."""
    odd = [_Oddity(way.cost, w, way, "reading") for w, way in zip(e.words, chosen, strict=True) if way.cost]
    pairs = list(zip(e.words, chosen, strict=True))
    heads = [(w, way) for w, way in pairs if way.kind != "free" and way.case != 1 and not _describes_other(w, way, pairs)]
    odd += _obliques(e, heads, pairs)
    firsts = [(w, way) for w, way in pairs if way.kind != "free" and way.case == 1]
    persons = {p for p, _ in e.slots} or {3}
    if persons <= {1, 2}:
        yield [*odd, *_beside_me(e, firsts)]
        return
    fitting = [(w, way) for w, way in firsts if not e.slots or e.several or (3, way.number) in e.slots]
    if not fitting:
        yield [*odd, *_nobody(e, firsts)]
    for doer in fitting:
        yield [*odd, *_beside_doer(e, doer, firsts, pairs)]


def _describes_other(w: W, way: _Way, pairs: list[tuple[W, _Way]]) -> bool:
    return way.kind in ("adj", "pron", "num") and any(x is not w and _fits(way, y) and (y.kind in ("noun", "me") or way.kind != "pron") for x, y in pairs if y.kind != "free")


def _fits(a: _Way, b: _Way) -> bool:
    return (a.case, a.number) == (b.case, b.number) and (not a.gender or not b.gender or a.gender == b.gender)


def _beside_me(e: _Scene, firsts: list[tuple[W, _Way]]) -> list[_Oddity]:
    """ahaM, tvam and an unnamed "I" or "you"."""
    numbers = {n for _, n in e.slots}
    odd = []
    for w, way in firsts:
        if way.kind == "pron" and way.gender == "n" and not e.copula and {1, 2} <= w.cases:
            odd.append(_Oddity(2, w, way, "second"))         # aham etat paWAmi: what is read, not who reads
        if way.kind in ("me", "pron") or w.lemma in _REASONS:
            continue
        same = way.number in numbers or e.several
        if way.kind in ("adj", "num"):
            fine = e.several and way.number > 1 or same and (way.gender != "n" or way.number == 1) or any(x is not w and y.kind != "me" and _fits(way, y) for x, y in firsts)
            odd += [] if fine else [_Oddity(3, w, way, "quality")]
        elif e.passive and e.v is not None and not any(y.kind == "me" for _, y in firsts) and not w.animate:
            odd.append(_Oddity(3, w, way, "person"))         # jalaM pIye
        elif w.animate is False and not e.copula or not same and w.animate:
            odd.append(_Oddity(3, w, way, "second" if not e.copula else "predicate"))
        elif not e.copula and w.animate and any(y.kind == "me" for _, y in firsts):
            odd.append(_Oddity(1.5 if not _next_is(e, w, _OF_IT | {"saha"}) else 3, w, way, "second"))
    return odd


def _nobody(e: _Scene, firsts: list[tuple[W, _Way]]) -> list[_Oddity]:
    """The doer is not named, though words stand there that look like one."""
    if e.v is None:
        return []
    at, way = firsts[0] if firsts else (e.v, None)
    looks = next((w for w in e.words if w.best_case == 1 and (w.noun and w.animate or w.pronoun) or e.copula and w.noun and _first(e, w, 1)), None)
    odd = [_Oddity(3, w, x, "count") for k, (w, x) in enumerate(firsts) if not any(_fits(x, y) and (y.kind == "noun" and x.kind != "noun" or n < k) for n, (_, y) in enumerate(firsts) if n != k)]
    if looks is not None and not firsts:
        way = _first(e, looks)
        return [_Oddity(2, looks, way, "count")] if way else []
    return odd or [_Oddity(1, at, way or _NOTHING, "unnamed")]


def _first(e: _Scene, w: W, below: float = 9) -> _Way | None:
    return next((y for y in _ways(e, w) if y.case == 1 and y.cost < below), None)


_NOTHING = _Way("free", "", 0, 0, 0, None)


def _beside_doer(e: _Scene, doer: tuple[W, _Way], firsts: list[tuple[W, _Way]], pairs: list[tuple[W, _Way]]) -> list[_Oddity]:
    d, me = doer
    odd = []
    if me.kind == "adj" and e.v is not None:                 # "the old one goes"; but in saH vfdDaH gacCati he is the doer
        odd.append(_Oddity(2 if any(y.kind != "adj" and _fits(me, y) for _, y in firsts) else 0.5, d, me, "doer"))
    nouns = [w for w, y in firsts if w is not d and y.kind == "noun"]
    if me.kind == "adj" and nouns and not any(_fits(me, y) for w, y in firsts if w in nouns):
        return [_Oddity(1.5 if _said_of_anything(e, me) else 3, d, me, "quality", nouns[0])]
    if d.animate is False and any(w.animate for w in nouns):
        odd.append(_Oddity(0.5, d, me, "doer"))
    if not d.animate and me.kind == "noun" and e.v is not None and not e.copula and any(w.i < d.i and w.noun and w.animate and way.case != 1 and any(_slot(e, y) for y in _ways(e, w)) for w, way in pairs):
        odd.append(_Oddity(1, d, me, "doer"))                # pakziRaH nIqAni vasanti: the birds, not the nests of a bird
    if d.animate is False and e.wants_object and e.v.topics() & _DONE_BY_PEOPLE and any(w.i < d.i and w.noun for w in e.words if {1, 2} <= w.cases):
        odd.append(_Oddity(2, d, me, "second", next(w for w in e.words if {1, 2} <= w.cases and w.noun)))     # manaH SAntiH icCati
    done = next((w for w in e.words if e.v is None and w.any(lambda r: r.krt in PASSIVE_KRT and r.case == 1 and r.gender == "n") and not w.any(lambda r: r.case == 1 and r.gender in ("m", "f"))), None)
    if done is not None and not e.several:                   # SikzakaH kim uktam
        odd += [_Oddity(2, w, way, "done-by", done) for w, way in firsts if w is not done and way.gender != "n" and (w.animate or w.pronoun)][:1]
    before = e.c.next(d, -1)
    if e.copula and nouns and before is not None and before.pronoun and before.only(7) and me.kind == "noun":
        odd.append(_Oddity(2, d, me, "pointed", before))
    if d.animate is False and me.gender == "n" and not e.several:
        lost = next((w for w in e.words if w is not d and w.noun and (w.animate or w.i < d.i and e.wants_object) and (x := _first(e, w, 1)) and x.number not in {n for _, n in e.slots}), None)
        if lost is not None and not any(w is lost for w in nouns):
            odd.append(_Oddity(2, lost, _first(e, lost), "count"))           # vanaM gacCati bAlikAH: not the wood goes to the girls
    if _next_is(e, d, _OF_IT) and any(y.kind == "noun" for w, y in firsts if w is not d):
        odd.append(_Oddity(3, d, me, "of"))
    for w, way in firsts:
        if w is d:
            continue
        if way.kind in ("adj", "num"):
            together = e.several and way.number > 1 and (way.gender != "f" or me.gender == "f")               # rAmaH sItA ca gatO
            if not together and not any(x is not w and _fits(way, y) and y.kind != "adj" for x, y in firsts) and not (me.kind == "adj" and _fits(way, me)):
                odd.append(_Oddity(1.5 if _said_of_anything(e, way) else 3, w, way, "quality", d))
            elif way.r.krt in PASSIVE_KRT - {"ta"} and e.v is not None and not e.copula:
                odd.append(_Oddity(1.5, w, way, "second", d))
        elif way.kind == "pron":
            if _he_for_her(e, way, d, me):
                odd.append(_Oddity(2, w, way, "sex", d))
            elif not e.several and not _fits(way, me) and (e.v is not None and not e.copula or way.number != me.number and not (way.gender == "n" and way.number == 1)):
                odd.append(_Oddity(3, w, way, "second", d))
        elif way.kind == "noun" and me.kind == "pron" and _fits(way, me):
            continue                                         # saH bAlakaH: one person
        elif way.kind == "noun" and me.kind == "pron" and _he_for_her(e, me, w, way):
            odd.append(_Oddity(2, d, me, "sex", w))
        elif way.kind == "noun" and not e.several:
            odd += _second_noun(e, d, me, w, way)
    if e.wants_object and not any(y.case == 2 for y in _taken_ways(e)) and (odd or d.animate is False and not d.topics() & _FORCES):
        somebody = any(w is not d and w.animate and any(y.kind == "noun" and y.case == 1 and y.cost < 1 for y in _ways(e, w)) for w in e.words)
        odd.append(_Oddity(2 if somebody and d.animate is False else 1, d, me, "object"))         # sevakaH BAraH vahati
    return odd


def _he_for_her(e: _Scene, he: _Way, w: W, her: _Way) -> bool:
    """ezaH mama saKI: "this" of a man, said of a woman."""
    return e.copula and not e.passive and (he.gender, her.gender) == ("m", "f") and he.number == her.number and her.kind == "noun" and bool(w.animate and w.topics() & {"family", "childhood", "people"})


def _slot(e: _Scene, way: _Way) -> bool:
    return way.case == 1 and way.cost < 1 and (3, way.number) in e.slots


def _said_of_anything(e: _Scene, way: _Way) -> bool:
    """DarmaH SreyaH, jIvanaM durlaBam: "is a good thing" in the neuter, whatever the gender of the subject (agree.neuter-pred)."""
    return way.gender == "n" and way.number == 1 and e.copula and way.r.lemma in _VERDICTS


def _taken_ways(e: _Scene) -> list[_Way]:
    return [y for w in e.words for y in _ways(e, w) if y.case == 2 and y.cost < 1]


def _second_noun(e: _Scene, d: W, me: _Way, w: W, way: _Way) -> list[_Oddity]:
    """A noun in the nominative beside the doer: what the doer is, another name for him, or a slip."""
    if _next_is(e, w, _OF_IT | {"saha"}):
        return [_Oddity(3, w, way, "of", d)]
    if e.copula or e.v is None:
        if way.number != me.number and (w.animate or me.kind == "pron" or me.number == 1 and way.gender != "n" and w.i > d.i and w.lemma not in _ALWAYS_MANY):
            return [_Oddity(3, w, way, "predicate", d)]
        if {me.gender, way.gender} == {"m", "f"}:
            for x, y, other in ((w, way, d), (d, me, w)):
                if other.animate and (_has_feminine(x) if y.gender == "m" else _has_masculine(x)):
                    return [_Oddity(2, x, y, "sex", other)]
        for x, y, other, its in ((w, way, d, me), (d, me, w, way)):
            quality = next((z for z in _ways(e, x) if z.kind == "adj" and z.case == 1 and z.number == its.number and z.cost < y.cost), None)
            if quality is not None and not x.animate and not any(z.kind == "adj" and _fits(z, its) for z in _ways(e, x)):
                return [_Oddity(1, x, quality, "quality", other)]                # patrARi haritAH: hardly "leaves are Harits"
        before = e.c.next(w, -1)
        if before is not None and before.pronoun and before.only(7) and any(y.number == way.number and y.gender in ("", way.gender) for y in _ways(e, before)):
            return [_Oddity(2, w, way, "pointed", before)]   # tasmin gfhaM mama janma aBavat
        return []
    if _fits(way, me) and any(x.top.members for x in (w, d)):
        return []                                            # alpakoSaH rAjA: a compound that describes him
    if way.number == me.number and w.animate and d.animate and way.gender == me.gender:
        return [] if abs(w.i - d.i) == 1 or w.top.pos == "name" or d.top.pos == "name" else [_Oddity(1, w, way, "second", d)]
    return [_Oddity(3, w, way, "second", d)]


def _other_sex(w: W, way: _Way) -> str:
    """gAyakaH -> gAyikA, SikzikA -> SikzakaH."""
    endings = {1: "ikA", 2: "ike", 3: "ikAH"} if way.gender == "m" else {1: "akaH", 2: "akO", 3: "akAH"}
    return w.lemma[:-3] + endings[way.number]


def _has_feminine(w: W) -> bool:
    """gAyaka, lekKaka, Sikzaka: a woman is gAyikA; but a mother can be a guru."""
    return w.lemma.endswith("aka") and bool(dictionary.by_lemma(w.lemma[:-3] + "ikA") or w.any(lambda r: r.krt == "aka"))


def _has_masculine(w: W) -> bool:
    """SikzikA beside mAtulaH."""
    return bool(w.animate) and w.lemma.endswith("ikA") and any(e.count for e in dictionary.by_lemma(w.lemma[:-3] + "aka"))


def _next_is(e: _Scene, w: W, words: frozenset[str]) -> bool:
    after = e.c.next(w)
    return after is not None and after.text in words


# ------------------------------------------------------------------ the other cases

def _obliques(e: _Scene, heads: list[tuple[W, _Way]], pairs: list[tuple[W, _Way]]) -> list[_Oddity]:
    odd: list[_Oddity] = []
    objects = []
    for w, way in heads:
        if _governed(e, w, way.case) or w.lemma in _REASONS and any(x.pronoun and not x.personal for x in e.words):
            continue
        if way.case == 2:
            if _next_is(e, w, _OF_IT) and not e.room:
                odd.append(_Oddity(3, w, way, "of"))
            elif e.where_only and "places" in w.topics():
                odd.append(_Oddity(2, w, way, "place"))
            elif way.kind == "adj" and not w.text.startswith("yaT") and e.copula and not e.passive and not w.any(lambda r: not r.nominal) and not e.room:
                odd.append(_Oddity(3, w, way, "quality"))    # vfkzaH viSAlam (asti): no action that it could describe
            elif not _adverbial(w, way):
                objects.append((w, way))
                odd += _this_before(e, w, way)
        elif way.case == 3:
            odd += _instrumental(e, w, way)
        elif way.case == 4:
            odd += _dative(e, w, way, pairs)
        elif way.case == 5 and w.animate and {4, 5} <= w.cases and 5 not in e.takes:
            odd += _dative(e, w, way, pairs)                 # nfpaH prajAByaH pAlayati
        elif way.case == 5 and "time" in w.topics() and 5 not in e.takes and e.c.next(w) is e.v:
            odd.append(_Oddity(2, w, way, "when"))
        elif way.case == 6:
            odd += _genitive(e, w, way, pairs)
        if way.kind == "adj" and not w.topics() & {"people", "family"}:
            odd += _parted(e, w, way)
        if way.case in (4, 5, 7):
            odd += _by_whom_to_do(e, w, way, pairs)
        if way.case not in (6, 7) and (way.case != 2 or _adverbial(w, way)) and (before := _in_that(e, w, way)) is not None:
            odd.append(_Oddity(2, w, way, "pointed", before))                    # asmin varzam, tasmin grAmAt
        if way.case in (3, 4, 5, 7):
            odd += _drunk(e, w, way, pairs)
    if len(objects) > 2:                                     # verbs are left out: "first look at the grammar, then at the sense"
        return odd
    if len(objects) > max(e.room, 1 if e.v is None else 0) and not e.several and not (len(objects) == 2 and _one_thing(*objects)):
        extra = next(((w, way) for w, way in objects if w.animate or way.kind == "me" or w.pronoun and way.gender != "n"), None) if e.room else None
        w, way = extra or objects[0]
        odd.append(_Oddity(3, w, way, "object-of-nothing" if not e.room else "two-objects"))
    return odd


def _in_that(e: _Scene, w: W, way: _Way) -> W | None:
    """tasmin, asmin right before a noun of its number that is not locative."""
    before = e.c.next(w, -1)
    if before is None or not before.pronoun or not before.only(7) or not w.topics() & {"time", "places", "home"}:
        return None
    return before if any(y.number == way.number and y.gender in ("", way.gender) for y in _ways(e, before)) else None


def _by_whom_to_do(e: _Scene, w: W, way: _Way, pairs: list[tuple[W, _Way]]) -> list[_Oddity]:
    """mat BojanaM KAditavyam: who has to do it is mayA or mama (2.3.71)."""
    task = next((x for x in e.words if x is not w and x.modifier and x.top.krt in GERUNDIVE and 1 in x.cases), None)
    if task is None or not (w.personal or w.animate) or way.case in e.takes or any(y.case in (3, 6) for _, y in pairs) or way.case != 5 and way.kind != "me":
        return []
    return [_Oddity(2, w, way, "to-do", task)]


def _drunk(e: _Scene, w: W, way: _Way, pairs: list[tuple[W, _Way]]) -> list[_Oddity]:
    """jale piba: a drink, and nothing else that is drunk."""
    if e.v is None or not e.wants_object or root(e.v.top) != "pA" or "food" not in w.topics() or w.topics() & {"things", "home"} or not w.noun or any(y.case == 2 for _, y in pairs):
        return []
    return [_Oddity(2, w, way, "what")]


def _this_before(e: _Scene, w: W, way: _Way) -> list[_Oddity]:
    """etat kaTAM: "this" right before a noun that is not neuter."""
    after = e.c.next(w)
    if way.kind != "pron" or way.gender != "n" or way.number != 1 or after is None or not after.noun or after.animate is not False or after.any(lambda r: r.gender == "n"):
        return []
    return [_Oddity(2, w, way, "parted", after)] if any(y.case == 2 for y in _ways(e, after)) else []


def _one_thing(a: tuple[W, _Way], b: tuple[W, _Way]) -> bool:
    """BrAtaraM rAmam: one person named twice; sItAM ... kaWoragarBAm: a compound that describes her."""
    return _fits(a[1], b[1]) and (abs(a[0].i - b[0].i) == 1 and False not in (a[0].animate, b[0].animate) or any(w.top.members and way.gender != "n" for w, way in (a, b)))


def _governed(e: _Scene, w: W, case: int) -> bool:
    """grAmaM prati, mayA saha: the little word beside it asks for this case."""
    beside = [x for x in (e.c.next(w), e.c.next(w, -1)) if x is not None and x.indeclinable and x.text not in _LIGHT]
    return any(case in f.cases for x in beside for one_set in library.frame_sets(x.top.entry) for f in one_set.frames)


_LIGHT = frozenset({"na", "eva", "api", "ca", "tu", "hi", "sma"})


def _adverbial(w: W, way: _Way) -> bool:
    """dinam, varzArAtram: how long. svArTam: what for. maDuram, kiYcit, tat: how, a little, therefore."""
    return "time" in w.topics() and "life" not in w.topics() or w.text.startswith(("yaT", "prati")) or w.lemma.endswith(_HOW_LONG) and w.lemma not in _HOW_LONG or way.number == 1 and way.gender == "n" and (way.kind in ("adj", "num") and not w.noun or way.kind == "pron" and way.r.lemma not in ("etad", "idam")) or w.any(lambda r: not r.nominal and r.score > 0.05) \
        or any(entry_count(r.entry) and r.pos == "ind" for r in w.rs)


def _instrumental(e: _Scene, w: W, way: _Way) -> list[_Oddity]:
    if e.passive or e.v is None or e.takes.get(3) or any(_verbal(x) for x in e.c if x is not w and x.i != e.v.i):
        return []
    if (w.personal or w.animate) and e.room > 1 and "speech" in e.v.topics():
        return [_Oddity(2, w, way, "whom")]                  # guruRA praSnaM pfcCAmi
    if w.personal or w.animate or w.pronoun and way.gender != "n":
        return [_Oddity(1.5 if way.number == 1 else 1, w, way, "by-whom")] if e.s.words[-1].text != "saha" else []
    if root(e.v.top) in _FEARING and not e.room:
        return [_Oddity(2, w, way, "source")]                # anDakAreRa biBeti
    return []


def _verbal(w: W) -> bool:
    """A participle or the like, which can have a doer and a purpose of its own."""
    return w.top is not None and w.any(lambda r: r.krt in _WITH_OBJECT | PASSIVE_KRT and r.score >= 0.3 * w.top.score) and not w.noun


def _dative(e: _Scene, w: W, way: _Way, pairs: list[tuple[W, _Way]]) -> list[_Oddity]:
    got = next((x for x in e.words if e.v is None and x.top.krt == "ta" and root(x.top) in _GOT and 1 in x.cases), None)
    if got is not None and way.kind == "me" and not any(y.case == 3 for _, y in pairs):
        return [_Oddity(2, w, way, "for-whom", got)]         # mahyaM patraM prAptam
    if e.v is None or e.takes.get(4) or any(_verbal(x) for x in e.c if x is not w and x.i != e.v.i):
        return []
    has_object = any(y.case == 2 for _, y in pairs)
    if way.kind == "me":
        person = 1 if way.r.lemma == "asmad" else 2
        if any(p == person for p, _ in e.slots) or e.v.topics() & _OF_MIND:
            return [_Oddity(2, w, way, "for-whom")]
    if e.v.topics() & _OF_MIND and w.animate:
        return [_Oddity(2, w, way, "for-whom")]
    if e.wants_object and not has_object and (w.animate is not False or w.topics() & _THINGS):     # but jYAnAya paWAmaH, "for the sake of"
        return [_Oddity(2, w, way, "for-whom")]
    return []


def _parted(e: _Scene, w: W, way: _Way) -> list[_Oddity]:
    """uttamAM kaTA: a describing word right before a noun of its gender and number, in another case."""
    after = e.c.next(w)
    if after is None or not after.noun or way.gender == "n" and way.case == 2 or w.any(lambda r: r.nominal and not r.krt and _kind(r) == "noun" and r.score > 0.5 * w.top.score):
        return []                                            # leKanyA BaginyE: a pen is a thing of its own
    cells = [y for y in _ways(e, after) if y.kind == "noun" and y.cost < 1]
    if any(_fits(way, y) for y in cells):
        return []
    near = next((y for y in cells if way.case != 6 and (y.gender, y.number) == (way.gender, way.number) or y.case == way.case), None)
    return [_Oddity(2, w, way, "parted", after)] if near else []


def _genitive(e: _Scene, w: W, way: _Way, pairs: list[tuple[W, _Way]]) -> list[_Oddity]:
    if not _owned(e, w, pairs) or _left(e, w) or _before_having_done(e, w):
        return [_Oddity(2, w, way, "owner")]
    if e.v is None or e.copula or e.takes.get(6) or way.kind == "me":
        return []
    if w.noun and w.animate is False and e.c.next(w) is e.v:
        return [_Oddity(2, w, way, "owner")]                 # aham udyAnasya aDAvam
    later = [x for x in e.c.words[e.c.at(w) + 1 : e.c.at(w) + 4] if x.i != e.v.i and (x.noun or x.modifier or x.top.krt or x.indeclinable and x.text not in _LIGHT)]
    missing = e.wants_object and not any(y.case == 2 for x, y in pairs)
    return [] if later or not missing else [_Oddity(2, w, way, "owner")]             # kroDaH gfhasya Banakti


def _left(e: _Scene, w: W) -> bool:
    """udyAnasya nirgatA: a place with a verb that asks "where from", and no word after it that could belong to the place."""
    if 5 not in e.takes or not w.noun or not w.topics() & {"places", "home"}:
        return False
    return not any(x.noun or x.text in _OF_IT or x.indeclinable and x.text not in _LIGHT for x in e.c.words[e.c.at(w) + 1 :])


def _before_having_done(e: _Scene, w: W) -> bool:
    """jAlasya CittvA, kaTAyAH leKitum: "having cut" asks "what?", and nothing stands there that belongs to the net."""
    after = e.c.next(w)
    if not w.noun or after is None or after.top is None or after.top.krt not in ("tva", "ya_absolutive", "tum") or not needs_object(after.top):
        return False
    return not any(6 in f.cases for one_set in library.frame_sets(after.top.entry) for f in one_set.frames) and not any(2 in x.cases for x in e.c.words[: e.c.at(w)])


def _owned(e: _Scene, w: W, pairs: list[tuple[W, _Way]]) -> bool:
    """A genitive needs something that belongs to it, or a verb or adjective that asks for it."""
    if e.copula or e.takes.get(6) or e.passive:
        return True
    return any(x is not w and (x.top.krt or y.kind in ("noun", "adj", "num") or y.kind == "free") for x, y in pairs) or any(x.text in _OF_IT or x.indeclinable and x.text not in _LIGHT for x in e.c)


# ------------------------------------------------------------------ the question, and what could be meant

_RULES = {
    "second": ("2.3.46", "case.role"), "of": ("2.3.50", "case.word-frame"), "predicate": ("agree.pred-noun",), "sex": ("agree.pred-noun",), "quality": ("agree.adj-noun",),
    "count": ("agree.verb-subject", "1.4.22"), "person": ("agree.verb-subject", "voice.passive"), "parted": ("agree.adj-noun",), "pointed": ("agree.adj-noun", "2.3.36"), "owner": ("2.3.50", "case.role"), "by-whom": ("2.3.18", "case.role"), "for-whom": ("2.3.13", "case.role"), "source": ("1.4.25", "case.verb-frame"),
    "whom": ("1.4.51", "case.verb-frame"), "when": ("2.3.36", "case.time"), "to-do": ("2.3.71", "voice.gerundive"), "done-by": ("voice.ta", "hindi.ne"), "what": ("2.3.2", "case.verb-frame"),
    "place": ("2.3.36", "case.verb-frame"), "object-of-nothing": ("2.3.2", "case.verb-frame"), "two-objects": ("2.3.2", "case.verb-frame"),
}
_CODE = {"parted": "agree.adj-noun", "predicate": "agree.pred-noun", "sex": "agree.pred-noun", "quality": "agree.adj-noun", "count": "agree.number", "person": "agree.person"}


def _ask(e: _Scene, o: _Oddity) -> Finding:
    w, v = o.at, e.v
    repairs = _repairs(e, o)
    names = {"w": w.text, "v": v.text if v else o.other.text if o.other else w.text, "d": o.other.text if o.other else w.text}
    title = with_words("{w} का यहाँ क्या काम है?", "What does {w} do in this sentence?", w=w.text)
    hints = [with_words("वाक्य के हर शब्द से पूछिए: कौन, किसको, किससे, किसके लिए, कहाँ से, किसका, कहाँ? {w} किस सवाल का जवाब है?",
                        "Ask of every word: who, whom or what, with what, for whom, from where, whose, where? Which question does {w} answer?", w=w.text)]
    if o.why in _CASES_ASKED:
        hints.append(bi("संस्कृत में यह काम शब्द की विभक्ति बताती है, उसकी जगह नहीं।", "In Sanskrit the case ending tells this, not the place in the sentence."))
    say = _WHY[o.why]
    return Finding(
        _CODE.get(o.why, "case.role"), "check", w.i, title, hints, explained(with_words(say[0], say[1], **{k: t for k, t in names.items() if "{" + k + "}" in say[0]}), _RULES[o.why][0]),
        _RULES[o.why], repairs, related=tuple(x.i for x in (o.other, v) if x is not None and x is not w)[:1], confidence=0.75, weight=20)


_CASES_ASKED = frozenset({"whom", "when", "to-do", "done-by", "what", "place", "second", "of", "owner", "by-whom", "for-whom", "source", "object-of-nothing", "two-objects"})
_WHY = {
    "second": ("{w} प्रथमा में है, यानी करने वाले की विभक्ति में। पर करने वाला पहले से है, और {w} उसके बारे में कुछ नहीं बताता। शायद वह चीज़, जगह या साधन बताना था।",
               "{w} is in the nominative, the case of the doer. But there already is a doer, and {w} says nothing about them. Perhaps it was meant as the thing, the place or the means."),
    "of": ("{w} के बाद वाला शब्द पूछता है “किसका?” या “किसके साथ?”, पर {w} की विभक्ति इसका जवाब नहीं देती।", "The word after {w} asks “of what?” or “with whom?”, and the case of {w} does not answer that."),
    "whom": ("हिन्दी में “गुरु से पूछता हूँ” कहते हैं। संस्कृत में {v} के साथ वह व्यक्ति भी द्वितीया में आता है, और साथ जाने वाले के लिए सह लिखते हैं।", "In Hindi one asks “from” somebody. With {v} Sanskrit puts the person in the accusative too; for a companion write saha."),
    "when": ("{w} समय बताता है। “कब?” के जवाब में सप्तमी आती है, और “कितनी देर?” के जवाब में द्वितीया।", "{w} is a time. “When?” is answered in the locative, “how long?” in the accusative."),
    "to-do": ("{d} बताता है कि क्या करना है। जिसे करना है, वह तृतीया में आता है, या षष्ठी में।", "{d} says what has to be done. The one who has to do it is in the instrumental, or in the genitive."),
    "done-by": ("{d} का अर्थ है “किया गया”। करने वाला इसके साथ तृतीया में आता है, जैसे हिन्दी में “ने” के साथ।", "{d} means “was done”. Beside it the doer is in the instrumental, like Hindi “ne”."),
    "what": ("{v} के साथ पूछिए “क्या?”। पीने की चीज़ {w} है, पर वह द्वितीया में नहीं है।", "With {v} ask “what?”. {w} is what one drinks, but it is not in the accusative."),
    "place": ("{v} के साथ पूछिए “कहाँ?”। {w} द्वितीया में है, जो “किधर, किस ओर” बताती है।", "With {v} ask “where?”. {w} is in the accusative, which tells “where to”."),
    "predicate": ("{w} उसी के बारे में बताता है जिसकी बात हो रही है। दोनों की गिनती (एक, दो, बहुत) एक होनी चाहिए।", "{w} says who somebody is. Both must count the same: one, two or many."),
    "parted": ("{w} और {d} साथ खड़े हैं, पर दोनों का मेल नहीं है। विशेषण और संज्ञा का लिंग, वचन और विभक्ति एक होते हैं।", "{w} and {d} stand together but do not match. An adjective has the gender, number and case of its noun."),
    "pointed": ("{d} और {w} साथ खड़े हैं, पर दोनों की विभक्ति अलग है। “उस … में” कहना हो तो दोनों सप्तमी में आते हैं।", "{d} and {w} stand together, but in different cases. For “in that …” both are locative."),
    "sex": ("{d} और {w} एक ही व्यक्ति हैं। ऐसे शब्दों का रूप पुरुष और स्त्री के लिए अलग होता है।", "{d} and {w} are one person. Words like this have one form for a man and another for a woman."),
    "quality": ("{w} किसी का गुण बताता है, पर वाक्य में ऐसा कोई शब्द नहीं जिससे उसका लिंग, वचन और विभक्ति मिले।", "{w} describes something, but no word in the sentence has the same gender, number and case."),
    "count": ("{w} करने वाला लगता है, पर उसकी गिनती {v} से नहीं मिलती। वाक्य तभी ठीक है जब करने वाला कोई और हो, जिसका नाम नहीं लिया।", "{w} looks like the doer, but its number is not that of {v}. The sentence is right only if somebody else, who is not named, does it."),
    "person": ("{w} के बारे में कुछ कहा जा रहा है, पर {v} “मैं/तुम” वाला रूप है।", "Something is said of {w}, but {v} is an “I” or “you” form."),
    "owner": ("{w} षष्ठी में है: “किसका”। पर वाक्य में ऐसा कुछ नहीं जो उसका हो।", "{w} is in the genitive, “whose”. But nothing in the sentence is theirs."),
    "by-whom": ("{w} तृतीया में है: “किससे, किसके द्वारा”। पर {v} के साथ करने वाला प्रथमा में आता है; साथ जाने वाले के लिए सह लिखना साफ़ है।", "{w} is in the instrumental, “by whom, with whom”. But the doer of {v} is nominative; for a companion saha makes it clear."),
    "for-whom": ("{w} चतुर्थी में है: “किसके लिए, किसको देना”। {v} ऐसा कुछ नहीं पूछता। हिन्दी का “मुझे, उसे” हर जगह चतुर्थी नहीं होता।", "{w} is in the dative, “for whom, given to whom”. {v} does not ask that. Hindi “mujhe, use” is not always a dative."),
    "source": ("{v} के साथ पूछिए “किससे?”: जिससे डर या अलगाव हो वह पञ्चमी में आता है, साधन की तृतीया में नहीं।", "With {v} ask “from what?”: what one fears or leaves is in the ablative, not in the instrumental of means."),
    "object-of-nothing": ("{w} द्वितीया में है: “किसको, क्या”। पर {v} किसी चीज़ पर नहीं किया जाता। शायद जगह या समय बताना था।", "{w} is in the accusative, “whom, what”. But {v} is not done to anything. Perhaps the place or the time was meant."),
    "two-objects": ("{v} के साथ एक ही शब्द द्वितीया में आता है, पर यहाँ एक से ज़्यादा हैं। {w} का काम कुछ और होगा: किसके लिए, किससे, कहाँ?", "{v} has room for one accusative, but there is more than one here. {w} must do something else: for whom, with what, where?"),
}


def _repairs(e: _Scene, o: _Oddity) -> list[Repair]:
    w, way = o.at, o.way
    out = []
    if o.why in ("count", "person") and e.v is not None:
        person = 3 if way.kind != "me" else 1 if way.r.lemma == "asmad" else 2
        out += [Repair(_change(e.v, f), (one(e.v, f),)) for f in conjugate(e.v.top, person=person, number=way.number)[:1]]
        out += [Repair(_change(w, f), (one(w, f),)) for n in sorted({n for p, n in e.slots if p == 3} - {way.number}) for f in reform(w.text, way.r, number=n)[:1]]
    if o.why in ("predicate", "quality", "sex") and o.other is not None:
        x = _first(e, o.other)
        if x is not None:
            gender = x.gender if o.why != "predicate" else None
            out += [Repair(_change(w, f), (one(w, f),)) for f in reform(w.text, way.r, number=x.number, **({"gender": gender} if gender else {}))[:1]]
    if o.why in ("predicate", "quality") and o.other is None and e.slots:
        number = min(n for _, n in e.slots)
        out += [Repair(_change(w, f), (one(w, f),)) for f in reform(w.text, way.r, number=number, **({"gender": "m"} if way.gender == "n" else {}))[:1]]
    if o.why == "parted" and o.other is not None:
        x = next(y for y in _ways(e, o.other) if y.kind == "noun")
        out = [Repair(_change(o.other, f), (one(o.other, f),)) for f in reform(o.other.text, x.r, case=way.case)[:1] if (x.gender, x.number) == (way.gender, way.number)]
        out += [Repair(_change(w, f), (one(w, f),)) for f in reform(w.text, way.r, gender=x.gender, number=x.number, case=x.case)[:1]]
    if o.why == "sex":
        good = reform(w.text, way.r, gender="f") if way.kind == "pron" else [_other_sex(w, way)]
        out = [Repair(_change(w, f), (one(w, f),)) for f in good[:1]]
    after = e.c.next(w)
    if o.why == "two-objects" and way.kind == "pron" and after is not None and after.noun:
        y = next((y for y in _ways(e, after) if y.kind == "noun" and y.case == 2), None)
        out += [Repair(_change(w, f), (one(w, f),)) for f in reform(w.text, way.r, gender=y.gender, number=y.number)[:1]] if y else []
    if o.why == "second" and way.kind == "noun" and w.animate and o.other is not None and o.other.pronoun and not o.other.personal and (x := _first(e, o.other)):
        out += [Repair(_change(o.other, f), (one(o.other, f),)) for f in reform(o.other.text, x.r, gender=way.gender, number=way.number)[:1]]
    if o.why == "second" and way.kind == "pron" and o.other is not None and (x := _first(e, o.other)):
        out += [Repair(_change(w, f), (one(w, f),)) for f in reform(w.text, way.r, gender=x.gender or None, number=x.number)[:1]]
        out += [Repair(_change(w, "tava"), (one(w, "tava"),))] if w.text == "te" else []
    for case in _cases(e, o):
        out += [Repair(_change(w, f), (one(w, f),)) for f in reform(w.text, way.r, case=case)[:1] if f != w.text]
    if o.why == "for-whom" and way.kind == "me" and e.v is not None:
        person = 1 if way.r.lemma == "asmad" else 2
        full = {(1, 1): "aham", (1, 2): "AvAm", (1, 3): "vayam", (2, 1): "tvam", (2, 2): "yuvAm", (2, 3): "yUyam"}
        out = [Repair(_change(w, full[person, n]), (one(w, full[person, n]),)) for p, n in sorted(e.slots) if p == person][:1] + out
    return [r for i, r in enumerate(out) if all(r.changes != x.changes for x in out[:i])][:4]


def _cases(e: _Scene, o: _Oddity) -> list[int]:
    """The cases that could have been meant, the likeliest first."""
    topics = o.at.topics()
    where = [7] if topics & {"places", "time", "home", "travel", "nature"} else []
    if o.why == "second":
        free = e.room > sum(w.best_case == 2 or w.cases >= {1, 2} for w in e.words if w is not o.at and w is not o.other)
        after = e.c.next(o.at)
        of = [6] if after is not None and after.noun and not after.only(1) else []
        away = [5] if topics & {"places", "water"} and 5 in e.takes or e.v is not None and root(e.v.top) in _TAKING else []
        return list(dict.fromkeys([*([2] if free else []), *of, *away, *where, 3, 7]))[:4]
    if o.why in ("place", "pointed"):
        return [7]
    if o.why == "of":
        after = e.c.next(o.at)
        return [3] if after is not None and after.text == "saha" else [6]
    if o.why in ("two-objects", "object-of-nothing"):
        somebody = o.at.animate or o.at.personal or o.at.pronoun and o.way.gender != "n"
        given = [case for case in (4, 5) if case in e.takes] or [4]
        what = [1] if e.copula and e.v is not None and not e.passive else []
        return list(dict.fromkeys([*what, *(given if somebody else []), *where, 3, 7, 6]))[:4]
    if o.why == "owner":
        return list(dict.fromkeys([2, *([5] if 5 in e.takes else []), *where, 1, 4]))
    return {"whom": [2], "when": [7, 2], "to-do": [3, 6], "done-by": [3], "what": [2], "by-whom": [1], "for-whom": [3] if e.v is None else [2, 6], "source": [5]}.get(o.why, [])


def _change(w: W, f: str):
    return with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=f)

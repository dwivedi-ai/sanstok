"""From a sentence to who does what in it.

The reader says what each word can be, and weigh.py how likely that is. Here the possibilities are fitted together: a
subject must agree with its verb, an adjective with its noun, a verb must have what it calls for. Every way that fits is
kept, because a change or a suggestion is only offered when all of them lead to the same words.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from itertools import product
from math import prod

from .. import reader
from ..contracts import Entry, Gender, Reading, Sentence, Word, sa
from ..text import align
from . import words
from .agreement import Agrees, together
from .errors import CannotBuild
from .roles import frame_sets
from .weigh import EVERYDAY, Seen, options

_PREDICATE_KRT = frozenset({"ta", "tavat", "tavya", "aniya", "ya_gerundive"})
_DUTY_KRT = frozenset({"tavya", "aniya", "ya_gerundive"})
_PASSIVE_KRT = _PREDICATE_KRT - {"tavat"}
_BE = frozenset({"as.v2", "BU.v1"})
_POINTING_OUT = frozenset({"tad", "etad", "idam", "adas"})
_STATES = frozenset({"kzuD", "tfz", "tuz", "tfp", "hfz", "mud", "kup", "kruD", "BI", "tras", "lajj", "smi", "vij", "kzuB", "muh",
                     "Kid", "Sram", "klam", "svap", "sad", "mf", "jan", "jF", "vfD", "duHK", "vyaT"})        # their -ta says how one is: "tired", "asleep"
WITH = ("saha", "sAkam", "sArDam", "samam", "vinA")
GOVERNING = frozenset({*WITH, "prati", "anu", "pari", "maDye", "purastAt", "kfte"})   # they stand right after their noun: mayA saha
_COMPLEX = frozenset({"yad", "yadA", "yadi", "yatra", "yaTA", "yatas", "yAvat", "iti", "cet"})
_FAINT = 0.12                                                # an analysis this much weaker than the best is not considered
_FAINTER = 0.004                                             # unless nothing fits: te bAlike staH, "those two girls are"
_MOST_WAYS = 1500
_VERB_OVERLOOKED = 2.0                                       # paWati is "reads" long before it is "in the reading one"
_NO_VERB = 0.7
_NOTHING_NAMED = 1.5                                         # neither a verb nor a nominative
_NOTHING_SAID = 0.6                                          # a noun and its adjectives only: "the learned Rama"
_ADVERB_BY_A_NOUN = 1.5                                      # but maDuram Palam is a sweet fruit
_OTHER_CUT = 2.0                                             # the reader puts the likeliest way of cutting the text first
_COMPOUND_CUT = 0.95                                         # but a compound no dictionary has may be two words: prasannABavam
_MARGIN = 0.9                                                # ways this near to the best one are taken seriously
_LOST = 2.3                                                  # when even the best way costs this much, we have not understood


@dataclass
class Phrase:
    """A noun with the words that agree with it, and the words that say whose it is."""
    head: Seen
    beside: list[Seen] = field(default_factory=list)
    owners: list[Seen] = field(default_factory=list)

    @property
    def case(self) -> int:
        return self.head.case

    def agrees(self) -> Agrees:
        f = self.head.f
        gender = f.gender or next((s.f.gender for s in self.beside if s.f.gender), None) or "m"      # SrAntA aham: a woman speaks
        return Agrees({"asmad": 1, "yuzmad": 2}.get(self.head.lemma, 3), f.number or 1, gender, living(self.head))

    def words(self) -> list[Seen]:
        return sorted([self.head, *self.beside], key=lambda s: s.index)


@dataclass
class Parsed:
    """One way the sentence fits together."""
    words: list[Seen]
    verb: Seen | None                                        # finite verb, or a participle doing its work
    helper: Seen | None                                      # AsIt in gataH AsIt
    subject: list[Phrase]
    predicate: list[Phrase]
    others: list[Phrase]
    cost: float
    joiner: str = "ca"

    def little(self, *lemmas: str) -> Seen | None:
        """The first of these little words in the sentence."""
        return next((s for s in self.words if s.f and s.f.pos == "ind" and s.lemma in lemmas and not s.krt), None)

    def not_the_verb(self) -> bool:
        """"Not" that denies some other word: karmaRA mahAn Bavati, na janmanA."""
        there = self.little("na", "mA")
        if there is None or self.verb is None:
            return False
        between = [s for s in self.words if there.index < s.index < self.verb.index]
        return there.index > self.verb.index or any(s.f is None or s.f.pos != "ind" and not s.adverb for s in between)

    @property
    def unknown(self) -> bool:
        return any(s.analysis is None for s in self.words)

    @property
    def passive(self) -> bool:
        if self.verb is None:
            return False
        return self.verb.f.voice in ("passive", "impersonal") or self.verb.krt in _PASSIVE_KRT and not self.tells_doer

    @property
    def tells_doer(self) -> bool:
        """gataH after its doer: active -ta."""
        if self.verb is None or self.verb.krt != "ta":
            return self.verb is not None and self.verb.krt == "tavat"
        return not self.done_by() and _may_tell_doer(self.verb) and not (
            self.subject and living(self.subject[0].head) is False)

    def done_by(self) -> list[Phrase]:
        """Persons in the instrumental who do the action: not those one goes with or without."""
        if self.little(*WITH):
            return []
        return [p for p in self.others if p.case == 3 and living(p.head) is not False]

    def agrees(self) -> Agrees | None:
        return together([p.agrees() for p in self.subject], self.joiner) if self.subject else None

    def shown_gender(self) -> Gender | None:
        """What the predicate tells of the gender of "I" and "you": aham bAlikA asmi, tvaM sundarI."""
        if any(p.head.lemma not in ("asmad", "yuzmad") for p in self.subject):
            return None
        heads = [p.head for p in self.predicate if p.head.f.pos not in ("n", "name") or living(p.head) is not False and p.head.f.gender != "n"]
        return next((h.f.gender for h in heads), None)

    def with_case(self, case: int) -> list[Phrase]:
        return [p for p in self.others if p.case == case]


def entry_of(seen: Seen) -> Entry | None:
    try:
        return words.entry(seen.id) if seen.id else None
    except CannotBuild:
        return None


def living(seen: Seen) -> bool | None:
    entry = entry_of(seen)
    if seen.lemma in ("asmad", "yuzmad", "Bavat"):
        return True
    return words.is_living(entry) if entry else None


def is_time(seen: Seen) -> bool:
    entry = entry_of(seen)
    return bool(entry and "time" in entry.topics)


def verb_id(seen: Seen) -> str:
    """The id the frames know it by: a causative is asked for as such."""
    entry = entry_of(seen)
    derived = seen.f.derived
    if entry and entry.verb and entry.verb.derived:
        return seen.id
    return f"{seen.id}:{derived}" if derived else seen.id


def _may_tell_doer(seen: Seen) -> bool:
    from .roles import ta_tells_doer
    verb = seen.analysis.verb
    return bool(verb) and ta_tells_doer(verb_id(seen), verb.root, verb.prefixes)


# ------------------------------------------------------------------ all the ways

def read(text: str) -> tuple[Reading, list[list[Parsed]]]:
    """The reading, and for each sentence every way it fits together, best first; empty when it is beyond us."""
    reading = reader.read(text)
    marks = [t.start for t in reading.tokens if t.kind == "punct"]
    return reading, [[] if _two_in_one(s, marks) else ways(s) for s in reading.sentences]


def _two_in_one(sentence: Sentence, marks: list[int]) -> bool:
    """Two statements in one sentence: two verbs, or something named on both sides of a comma."""
    best = {w.start: max(w.analyses, key=lambda a: a.score).features for w in sentence.words if w.analyses}
    if sum(f.lakara is not None for f in best.values()) > 1:
        return True
    asked = sum(w.text.slp1 in ("kaH", "kA") for w in sentence.words)
    if asked > 1:
        return True
    named = [start for start, f in best.items() if f.case == 1 or f.lakara]
    return any(min(named) < m < max(named) for m in marks if named)


def ways(sentence: Sentence) -> list[Parsed]:
    found = _ways(sentence, _FAINT)
    if found and any(_two_unnamed(p) for p in found):        # mitre AgacCataH: "two friends come", though mitre is mostly "in a friend"
        return _ways(sentence, _FAINTER)
    return found or _ways(sentence, _FAINTER)


def _two_unnamed(p: Parsed) -> bool:
    return not p.subject and not p.passive and p.verb is not None and p.verb.finite and (p.verb.f.person, p.verb.f.number) == (3, 2)


def _ways(sentence: Sentence, faint: float) -> list[Parsed]:
    found: list[Parsed] = []
    seen: set[tuple[str, ...]] = set()
    lines = [[_with_visarga(w) for w in line] for line in (sentence.words, *sentence.alternatives)]
    first = _as_typed(lines)
    for line in lines:
        spelled = tuple(w.text.slp1 for w in line)
        if spelled not in seen:
            apart = 0.0 if line is first else _COMPOUND_CUT if _takes_apart(line, first) else _OTHER_CUT
            seen.add(spelled)
            for one in _of_line(line, faint):
                one.cost += apart
                found.append(one)
    found.sort(key=lambda p: p.cost)
    return [p for p in found if p.cost <= found[0].cost + _MARGIN] if found and found[0].cost < _LOST else []


def _with_visarga(word: Word) -> Word:
    """sa gacCati: "he" loses its H before other words (6.1.132). It is read as the pronoun, never as the rare sa."""
    if word.text.slp1 not in ("sa", "eza"):
        return word
    he = [a for a in word.analyses if a.lemma.slp1 in ("tad", "etad") and a.features.case == 1]
    return word.model_copy(update={"text": sa(word.text.slp1 + "H"), "analyses": he}) if he else word


def _as_typed(lines: list[list[Word]]) -> list[Word]:
    """The reader's first cutting, unless another one finds the same places filled by the very words that were typed: tAn na
    can stand for tAm na, but is tAn na."""
    def same_places(line: list[Word]) -> bool:
        return [(w.start, w.end) for w in line] == [(w.start, w.end) for w in lines[0]]

    def changed(line: list[Word]) -> int:
        return sum(align(w.surface).slp1 not in (w.text.slp1, w.text.slp1[:-1] + "M") or _called(w) for w in line)
    return min((line for line in lines if same_places(line)), key=changed)


def _called(word: Word) -> bool:
    """AkASa uqqIyante is AkASe, "in the sky", and not "O sky"."""
    best = max(word.analyses, key=lambda a: a.score, default=None)
    return best is not None and best.features.case == 8


def _takes_apart(line: list[Word], first: list[Word]) -> bool:
    """The same words, but a compound of the first cutting stands here as two words."""
    kept = {(w.start, w.text.slp1) for w in first if not any(a.members for a in w.analyses[:1])}
    return len(line) > len(first) > len(kept) and kept <= {(w.start, w.text.slp1) for w in line}


def _of_line(line: Sequence[Word], faint: float) -> list[Parsed]:
    if any(_links_clauses(w) for w in line):
        return []
    choices = [options(w, faint) for w in line]
    while prod(map(len, choices)) > _MOST_WAYS:
        max(choices, key=len).pop()
    fitted = [fit([s for s, _ in chosen], sum(c for _, c in chosen)) for chosen in product(*choices)]
    restored = {w.index for w in line if w.text.slp1.endswith("AH") and align(w.surface).slp1.endswith("A")}
    found = [p for p in fitted if p and not _many_by_guess(p, restored)]
    likely_verb = any(s.finite and c < 0.7 for one in choices for s, c in one)
    verb_fits = any(p.verb is not None and p.verb.finite for p in found)
    for p in found:
        if likely_verb and not any(s.finite for s in p.words) or verb_fits and p.verb is None:
            p.cost += _VERB_OVERLOOKED
    return found


def _many_by_guess(p: Parsed, restored: set[int]) -> bool:
    """mIrA mama mitram: read as mIrAH, "the Miras", when no other word is plural. More likely a name we do not know."""
    heads = [q.head for q in [*p.subject, *p.predicate]]
    if not any(h.index in restored and h.f.number == 3 for h in heads):
        return False
    return not any(s.index not in restored and s.f and s.f.number == 3 and (s.finite or s.case == 1) for s in p.words)


def _links_clauses(word: Word) -> bool:
    best = max(word.analyses, key=lambda a: a.score, default=None)
    return best is not None and best.lemma.slp1 in _COMPLEX


# ------------------------------------------------------------------ one way

def fit(line: list[Seen], cost: float = 0.0) -> Parsed | None:
    """Fit the words together; None when they do not make one simple sentence."""
    if any(s.lemma in _COMPLEX for s in line):
        return None
    verb, helper = _verb(line)
    if verb is False:
        return None
    if any(s.adverb for s in line) and (verb is None or verb.id in _BE):
        return None                                          # Palam maDuram asti: sweet, not sweetly
    rest = [s for s in line if s.case and s is not verb]
    phrases, loose = _phrases(rest)
    loose += sum(_ADVERB_BY_A_NOUN for s in line if s.adverb and any(_match(s, p.head) for p in phrases))
    joiner = "vA" if any(s.lemma == "vA" for s in line) else "ca"
    joined = joiner == "vA" or any(s.lemma == "ca" for s in line)
    named = [p for p in phrases if p.case == 1]
    others = [p for p in phrases if p.case != 1]
    subject, predicate, extra = _split(named, verb, joined, alone=not others)
    if subject is None:
        return None
    parsed = Parsed(line, verb, helper, subject, predicate, others, cost + loose + extra, joiner)
    if not _agree(parsed):
        return None
    parsed.cost += _missing(parsed)
    waiting = any(p.case == 2 for p in others)               # bAlakaH Palam: the verb is still to come
    if verb is None:
        parsed.cost += _NO_VERB + (_NOTHING_NAMED if not subject else 0.0 if predicate or waiting else _NOTHING_SAID)
    return parsed


def _verb(line: list[Seen]) -> tuple[Seen | None | bool, Seen | None]:
    finite = [s for s in line if s.finite]
    if len(finite) > 1:
        return False, None
    krt = [s for s in line if s.krt in _PREDICATE_KRT and s.case == 1]
    if sum(_after_its_noun(s, line) for s in krt) > 1:
        return False, None                                   # sarpaH dfzwaH hataH ca: two things are said
    if finite and not (finite[0].id == "as.v2" and krt and krt[-1].index == finite[0].index - 1 and _after_its_noun(krt[-1], line)
                       and not _tells_a_state(krt[-1])):
        return finite[0], None
    if krt:
        return krt[-1], finite[0] if finite else None
    return (finite[0] if finite else None), None


def _tells_a_state(krt: Seen) -> bool:
    """SrAntaH asmi is "I am tired", kzuDitaH asmi "I am hungry": the past is SrAntaH Asam, not aSrAmyam. In the same way
    kartavyam asti, ramaRIyam asti have kartavyam AsIt, ramaRIyam AsIt."""
    if krt.krt in _DUTY_KRT:
        return True
    return krt.krt == "ta" and krt.analysis.verb is not None and krt.analysis.verb.root in _STATES


def _after_its_noun(krt: Seen, line: list[Seen]) -> bool:
    """sarpaH mftaH AsIt, "the snake had died", but mftaH sarpaH AsIt, "there was a dead snake"."""
    return krt.krt not in ("ta", "tavat") or any(s.case == 1 and s.index < krt.index for s in line) or not any(s.case == 1 and s is not krt for s in line)


def _phrases(line: list[Seen]) -> tuple[list[Phrase], float]:
    """Adjectives go to the nearest noun they agree with, genitives to the noun after them."""
    heads = [Phrase(s) for s in line if s.is_noun and s.case != 6]
    cost = 0.0
    for s in (s for s in line if not s.is_noun and s.case != 6):
        near = min((p for p in heads if _match(s, p.head)), key=lambda p: (p.head.index < s.index, abs(p.head.index - s.index)), default=None)
        if near:
            near.beside.append(s)
        else:
            heads.append(Phrase(s))
            cost += 0.0 if s.f.pos == "pron" else 1.0        # an adjective doing the work of a noun
    heads.sort(key=lambda p: p.head.index)
    for s in (s for s in line if s.case == 6):
        after = next((p for p in heads if p.head.index > s.index), None)
        if after:
            after.owners.append(s)
        else:
            heads.append(Phrase(s))
            cost += 0.5
    return heads, cost


def _value(s: Seen) -> int:
    entry = entry_of(s)
    return (words.numeral(entry) or 0) if entry else 0


def _match(s: Seen, head: Seen) -> bool:
    a, b = s.f, head.f
    if a.pos == "num" and a.number == 1 and b.number == 3 and words.counts_as_noun(_value(s)):
        return a.case == b.case                              # viMSatiH bAlakAH
    if head.lemma in ("asmad", "yuzmad") and (s.lemma in EVERYDAY or a.gender == "n"):
        return False                                         # aham Bojanam KAdAmi: the food, not "I, eating"
    return a.case == b.case and a.number == b.number and (a.gender is None or b.gender is None or a.gender == b.gender)


def _split(named: list[Phrase], verb: Seen | None, joined: bool, alone: bool) -> tuple[list[Phrase] | None, list[Phrase], float]:
    """Subject and predicate among the nominatives."""
    being = verb is None or verb.id in _BE and not verb.krt
    if len(named) <= 1:
        if being and named and named[0].beside:
            return _described(named[0], alone)
        if being and verb is not None and named and _only_describes(named[0].head):
            return [], named, 0.0                             # kuSalI asmi: "I am well"
        return named, [], 0.0
    if joined and not being:
        return named, [], 0.0
    if not being:
        return None, [], 0.0
    if joined:
        return None, [], 0.0                                  # who is what among three: not guessed
    if len(named) > 2:
        return None, [], 0.0
    first, second = sorted(named, key=lambda p: (_subjecthood(p), p.head.index))
    unlike = {living(first.head), living(second.head)} == {True, False} or _other_gender(first.head, second.head)
    return [first], [second], 2.0 if unlike else 0.0          # bAlakaH Palam: "the boy ... a fruit", hardly "the boy is a fruit"


def _only_describes(s: Seen) -> bool:
    return s.f.pos == "adj" and s.lemma != "Bavat"


def _other_gender(he: Seen, thing: Seen) -> bool:
    """sA pustakam: "she ... a book", for "that is a book" is tat pustakam."""
    return he.lemma in _POINTING_OUT and living(thing) is False and he.f.gender != thing.f.gender


def _described(one: Phrase, alone: bool) -> tuple[list[Phrase], list[Phrase], float]:
    """bAlikA sundarI asti: an adjective after its noun is what is said of it. saH CAtraH asti: he is a student."""
    after = [s for s in one.beside if s.index > one.head.index]
    if not after:
        first = min(one.beside, key=lambda s: s.index)
        if alone and first.lemma in _POINTING_OUT:
            return [Phrase(first)], [Phrase(one.head, [s for s in one.beside if s is not first], one.owners)], 0.0
        return [one], [], 0.0
    return [Phrase(one.head, [s for s in one.beside if s not in after], one.owners)], [Phrase(s) for s in after], 0.0


def _subjecthood(p: Phrase) -> int:
    if p.head.lemma in ("asmad", "yuzmad", "Bavat"):
        return 0
    if p.head.f.pos == "pron" and p.head.lemma != "kim":
        return 1
    return 2 if p.head.f.pos == "name" else 3


def _agree(p: Parsed) -> bool:
    agrees, bearer = p.agrees(), p.helper or p.verb
    if p.verb is not None and p.verb.finite or p.helper:
        f = bearer.f
        if agrees and (agrees.number, agrees.person) != (f.number, f.person):
            return False
        if not agrees and any(q.head.f.number != f.number for q in p.predicate):
            return False
    if p.verb is not None and p.verb.krt:
        f = p.verb.f
        if agrees is None:
            return p.helper is not None or f.gender == "n" and f.number == 1
        if agrees.number != f.number or agrees.person == 3 and not agrees.disputed and agrees.gender != f.gender:
            return False
    return all(_fits_predicate(agrees, one) for one in p.predicate) if agrees else True


def _fits_predicate(agrees: Agrees, one: Phrase) -> bool:
    f = one.head.f
    if one.head.f.pos in ("n", "name"):
        return f.number <= agrees.number                     # vedAH pramARam, but one girl is not friends: bAlakA mitrARi is bAlakAH
    return f.number == agrees.number and (agrees.person < 3 or f.gender == agrees.gender)


# ------------------------------------------------------------------ what speaks against a way

def _missing(p: Parsed) -> float:
    """Cost of what the verb calls for and does not get, and of cases it does not call for."""
    cost = 0.0
    if any(s.case == 8 for s in p.words):
        cost += 0.0 if p.verb is not None and p.verb.finite and p.verb.f.person == 2 else 1.0
    if p.verb is None or not p.verb.id:
        return cost + (1.2 if any(o.case == 2 for o in p.others) else 0.0)
    cost += _beside_nonfinite(p)
    if not p.subject and p.verb.finite and p.verb.f.person == 3 and not p.passive:
        cost += 1.0 + _two_unnamed(p)                        # he, she, they are seldom left out, "those two" hardly ever
    sets = frame_sets(verb_id(p.verb))
    if not sets or sets[0].basis == "unknown":
        return cost
    if any(s.text == "mA" and s.case == 2 for s in p.words) and p.verb.f.lakara in ("lun", "lot"):
        cost += 2.0                                          # mA gamaH: "don't", not "me"
    if not p.subject and p.verb.finite and p.verb.f.person == 3 and not p.passive:
        if any(living(o.head) for o in p.done_by()):
            cost += 2.5                                      # janakena ... datte: "given by father", not "gives"
        if p.verb.f.number > 1 and any(o.case == 2 and living(o.head) and o.head.f.number == p.verb.f.number and _also_nominative(o.head) for o in p.others):
            cost += 0.5                                      # bAlakO paWataH: the two boys are the ones who read
    objects = [o for o in p.others if o.case == 2 and not is_time(o.head)]
    governed = any(s.lemma in ("prati", "vinA", "pari", "anu", "yAvat", "paritas", "aBitas", "uBayatas", "sarvatas") for s in p.words)
    inner = any(s.krt in ("tva", "ya_absolutive", "tum", "at", "ana") for s in p.words)
    if p.passive:
        return cost + (2.0 if objects and not p.subject and not inner else 0.0)
    wanted = max((sum(2 in f.cases for f in one.frames) for one in sets), default=0)
    unsure = any(q.head.f.gender == "n" for q in p.subject)  # nominative and accusative look the same
    lifeless = unsure and any(living(q.head) is False for q in p.subject)
    needs = all(any(f.required and f.cases[0] == 2 and (lifeless or f.role != "place") for f in one.frames) for one in sets)
    asked = [o for o in objects if o.head.id == "kim.pron"]
    if asked and not any(2 in f.cases and f.role != "place" for one in sets for f in one.frames):
        cost += 1.0                                          # kiM gacCati: "does he go?", not "what does he go to?"
    if needs and not objects and not p.verb.krt:
        cost += 2.5 if lifeless else 1.0 if unsure else 0.5  # Palam KAdati, gfham gacCati: a house does not go
    elif unsure and not objects and not p.verb.krt and any(2 in f.cases and (lifeless or f.required and f.role != "place") for one in sets for f in one.frames):
        cost += 1.0                                          # mitram jAnAti, satyam vadati: who knows, or what is said?
    if needs and objects and lifeless:
        cost += 1.5
    if len(objects) > wanted and not governed and not inner:
        cost += 3.0
    return cost


def _also_nominative(s: Seen) -> bool:
    """In these the nominative and the accusative look the same (every dual, neuters, feminine plurals)."""
    return s.f.number == 2 or s.f.gender == "n" or s.f.gender == "f" and s.f.number == 3 and s.lemma[-1:] in ("A", "I", "U")


def _beside_nonfinite(p: Parsed) -> float:
    """vanaM gatvA: what stands right before "having gone" belongs to it, and is not the subject."""
    after = {s.index + 1 for q in p.subject for s in q.words() if s.f.gender == "n"}
    return sum(1.5 for s in p.words if s.krt in ("tva", "ya_absolutive", "tum") and s.index in after)

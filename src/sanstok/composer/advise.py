"""What the sentence around the cursor still lacks, and what could be put in, in the exact form it needs."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from functools import lru_cache

from .. import corpus
from ..contracts import Advice, Bi, Entry, Form, Reading, Sentence, Slot, Style, Suggestion
from ..paths import MissingData
from . import order, pairs, places, say, words
from .agreement import Agrees
from .draft import Item, flags_for, items, style_of
from .edits import put_in
from .parse import GOVERNING, Parsed, Phrase, Seen, entry_of, is_time, living, read
from .respell import NoChange, state
from .verbal import asks, front, is_being
from .wording import CASES, GENDERS, NUMBERS, WHO, bi

_EACH = 3                                                    # suggestions for one place


@dataclass
class Desk:
    """The sentence being written, and all that is needed to put a word into it."""
    text: str
    reading: Reading
    parsed: Parsed
    line: list[Item]
    span: tuple[int, int]
    style: Style
    cursor: int
    doubtful: frozenset[str]                                 # places that another likely reading finds filled

    def offer(self, form: Form, entry: Entry, why: Bi, before: Seen | None) -> Suggestion | None:
        at = next((n for n, i in enumerate(self.line) if before and i.key == (0, before.index)), len(self.line))
        new = Item(form.text.slp1, flags_for(form.text.slp1, form.features, entry.lemma.slp1))
        written = put_in(self.text, self.span, self.line, at, new, self.style, self.reading.script)
        if written is None:
            return None
        return Suggestion(text=form.text, entry_id=entry.id, features=form.features, why=why, edits=written.edits, result=written.result)


# ------------------------------------------------------------------ the public function

def advise(text: str, cursor: int, style: Style = "lasting") -> Advice:
    """The places of the sentence around the cursor, filled and open, and words to add there.

    Slots are questions: who? what? to whom? `filled_by` is the number of the word (`Word.index`) that answers. Suggestions
    come in the order of need: what the verb cannot do without, then what may be added. A sentence we cannot follow gets none.
    `style` is the person's usual way of joining words, for a sentence that does not show it.
    """
    if not text.strip():
        return _blank(text, style)
    desk = _desk(text, cursor, style)
    if desk is None:
        return Advice(slots=[], suggestions=[])
    slots = places.slots(desk.parsed)
    try:
        found = _unique(_suggest(desk, [s for s in slots if s.role not in desk.doubtful]))
    except NoChange:                                          # only a name called, or a lone question word
        found = []
    return Advice(slots=slots, suggestions=found)


def _blank(text: str, style: Style) -> Advice:
    slots = [Slot(role="agent", question=places.WHO, cases=[1], required=True), Slot(role="verb", question=places.DOES, cases=[], required=True)]
    found = []
    for entry_id in ("asmad.pron", "tad.pron", *pairs.DOERS):
        entry = words.entry(entry_id)
        form = words.noun(words.spec_of(entry), words.gender_of(entry), 1, 1)
        written = put_in(text, (0, len(text)), [], 0, Item(form.text.slp1), style, "devanagari")
        found.append(Suggestion(text=form.text, entry_id=entry_id, features=form.features, why=_why(entry, 1, places.WHO, _CALLED.get((entry_id, "m"))), edits=written.edits, result=written.result))
    return Advice(slots=slots, suggestions=found)


def _desk(text: str, cursor: int, style: Style) -> Desk | None:
    reading, found = read(text)
    if not reading.sentences:
        return None
    at = min(range(len(found)), key=lambda n: _distance(reading.sentences[n], cursor))
    if not found[at]:
        return None
    parsed = found[at][0]
    line = items(reading.model_copy(update={"tokens": [t for t in reading.tokens if t.kind not in ("punct",)]}), [parsed.words])
    if not line:
        return None
    span = min(s.start for s in parsed.words), max(s.end for s in parsed.words)
    filled = {s.role for other in found[at][1:] for s in places.slots(other) if s.filled_by is not None}
    doubtful = filled - {s.role for s in places.slots(parsed) if s.filled_by is not None}
    return Desk(text, reading, parsed, line, span, style_of(text[span[0] : span[1]], line, style), cursor, frozenset(doubtful))


def _distance(sentence: Sentence, cursor: int) -> tuple[int, int]:
    """Nought inside the sentence; after its full stop the next one is as near, so the earlier wins only when it is nearer."""
    return max(sentence.start - cursor, cursor - sentence.end, 0), -sentence.start


# ------------------------------------------------------------------ suggestions

def _suggest(desk: Desk, slots: list[Slot]) -> Iterator[Suggestion | None]:
    p = desk.parsed
    open_slots = {s.role: s for s in slots if s.filled_by is None}
    if p.verb is None:
        if p.predicate:
            yield from _is(desk)
        these = _these(p)
        if these or not p.predicate:
            yield from _verbs(replace(desk, parsed=these) if these else desk)
    needed = [s for s in open_slots.values() if s.required and s.role not in ("agent", "verb")]
    wished = [s for s in open_slots.values() if not s.required and s.role in ("object", "content", "recipient", "place", "instrument")]
    for slot in needed:
        yield from _participants(desk, slot)
    if "agent" in open_slots and p.verb is not None and not p.passive:
        yield from _subjects(desk)
    yield from _adjectives(desk)
    for slot in wished:
        yield from _participants(desk, slot)
    yield from _adverbs(desk, open_slots)
    yield from _links(desk)


def _these(p: Parsed) -> Parsed | None:
    """ete bAlakAH is "these are boys", but as well "these boys ...", with the verb still to come."""
    if len(p.subject) != 1 or len(p.predicate) != 1 or p.subject[0].head.f.pos != "pron" or p.subject[0].head.lemma in ("asmad", "yuzmad", "Bavat"):
        return None
    pointing, noun = p.subject[0].head, p.predicate[0]
    if noun.head.f.pos not in ("n", "name") or noun.head.index != pointing.index + 1 + len(noun.beside) + len(noun.owners):
        return None
    return replace(p, subject=[Phrase(noun.head, [pointing, *noun.beside], noun.owners)], predicate=[])


def _unique(found: Iterable[Suggestion | None]) -> list[Suggestion]:
    kept: dict[str, Suggestion] = {}
    for s in found:
        if s and s.result not in kept:
            kept[s.result] = s
    return list(kept.values())


_CALLED = {("tad.pron", "m"): bi("वह (पुरुष)", "he"), ("tad.pron", "f"): bi("वह (स्त्री)", "she")}


def _why(entry: Entry, case: int, question: Bi, name: Bi | None = None) -> Bi:
    name = name or words.gloss(entry.id)
    return bi(f"“{name.hi}”: {question.hi} इस प्रश्न का उत्तर {CASES[case].hi} में आता है।", f"“{name.en}” answers “{question.en}”, so it takes {CASES[case].en}.")


@lru_cache(maxsize=50_000)
def _together(first: str, second: str) -> float:
    """How much more often than by chance the corpus puts them side by side; 0 without a corpus."""
    try:
        return corpus.follows(first, second)
    except MissingData:
        return 0.0


def _best(ids: Iterable[str], beside: str, *, before: bool = True) -> list[Entry]:
    """Our own choice first, reordered where the corpus has clear evidence."""
    found = [words.entry(i) for i in dict.fromkeys(ids)]
    if not beside:
        return found
    strong = {e.id: _together(*((e.lemma.slp1, beside) if before else (beside, e.lemma.slp1))) for e in found}
    return sorted(found, key=lambda e: -strong[e.id] if strong[e.id] > 1.0 else 0.0)


def _there(p: Parsed) -> set[str]:
    return {s.id for s in p.words}


# a missing verb

def _verbs(desk: Desk) -> Iterator[Suggestion | None]:
    p = desk.parsed
    if p.unknown or places.says_all(p):
        return                                                # the word we do not know may be the verb
    if not p.subject and any(o.case == 3 and living(o.head) is not False for o in p.others):
        return                                                # rAmeRa: "by Rama" or "with Rama", and no plain verb fits the first
    agrees = p.agrees() or Agrees(3, 1, "m")
    ids, near = _what_may_happen(p, agrees)
    who = WHO[agrees.person, agrees.number]
    for entry in _best(ids, near, before=False)[: _EACH + 1]:
        form = words.finite(entry.verb, "lat", agrees.person, agrees.number)
        name = words.gloss(entry.id)
        why = bi(f"वाक्य में क्रिया नहीं है। “{name.hi}”, वर्तमान काल, करने वाले के अनुसार ({who.hi})।",
                 f"The sentence has no verb. “{name.en}”, present, matching the doer ({who.en}).")
        yield desk.offer(form, entry, why, None)


def _what_may_happen(p: Parsed, agrees: Agrees) -> tuple[tuple[str, ...], str]:
    """Verbs for the words that are there, and the word the corpus is asked about."""
    done_to = next((o.head for o in p.others if o.case == 2 and not is_time(o.head)), None)
    doer = p.subject[0].head if p.subject else None
    if done_to:
        return _done_to(done_to, doer), done_to.lemma
    beside = next((o.head for o in p.others if o.case in pairs.BY_CASE and not is_time(o.head)), None)
    if beside:
        return _beside(beside) if not doer or _is_person(doer) else (), beside.lemma
    if doer is None:
        return (), ""
    others = pairs.PERSONS_DO if agrees.living and _is_person(doer) else pairs.ANIMALS_DO if agrees.living else ("as.v2",)
    return pairs.DOES.get(doer.id, others), doer.lemma


def _beside(word: Seen) -> tuple[str, ...]:
    """vane vasati, but udyAne krIqati: only what is done in such a place."""
    verbs = pairs.BY_CASE[word.case]
    if word.case == 7:
        return tuple(v for v in verbs if word.id in pairs.PLACES[v])
    return verbs if (living(word) if word.case == 4 else places.is_somewhere(word)) else ()


def _done_to(thing: Seen, doer: Seen | None) -> tuple[str, ...]:
    if doer and not _is_person(doer):
        return ("KAd.v1",) if thing.id in pairs.FOOD_OF.get(doer.id, ()) else pairs.DONE_TO_BEINGS if living(doer) else ()
    ours = tuple(verb for verb, things in {**pairs.OBJECTS, **pairs.GOALS}.items() if thing.id in (*things, *pairs.GOALS.get(verb, ())))
    topics = places.topics(thing)
    more = pairs.DONE_TO_BEINGS if living(thing) or topics & pairs.SEEN else pairs.DONE_TO_THINGS if topics & pairs.IN_THE_HAND else ()
    return (*ours, *more)


def _is_person(seen: Seen) -> bool:
    return living(seen) is not False and "animals" not in places.topics(seen)


def _is(desk: Desk) -> Iterator[Suggestion | None]:
    agrees = desk.parsed.agrees()
    if agrees:
        entry = words.entry("as.v2")
        yield desk.offer(words.finite(entry.verb, "lat", agrees.person, agrees.number), entry, say.IS_OPTIONAL, None)


# who?

def _subjects(desk: Desk) -> Iterator[Suggestion | None]:
    p = desk.parsed
    now = state(p)
    before = _head_of_sentence(p)
    pronoun = {1: "asmad.pron", 2: "yuzmad.pron", 3: "tad.pron"}[now.person]
    if p.verb.id in pairs.NO_ONE_DOES:
        return
    matched = p.verb.krt or p.predicate                       # saH kuSalI, but sA kuSalinI
    choices: list[tuple[str, str]] = [(pronoun, now.gender if matched else "m")]
    if now.person == 3 and p.verb.id in pairs.DOERS_OF:
        choices = [(e, "") for e in pairs.DOERS_OF[p.verb.id]]
    elif now.person == 3:
        if not matched:
            choices.append((pronoun, "f"))
        choices += [(e, "") for e in pairs.DOERS[:2]]
    for entry_id, gender in choices:
        entry = words.entry(entry_id)
        shown = words.gender_of(entry, gender) if gender else words.gender_of(entry)
        if matched and shown != now.gender or entry_id in _there(p):
            continue
        form = words.noun(words.spec_of(entry), shown, 1, now.number)
        yield desk.offer(form, entry, _why(entry, 1, places.WHO, _CALLED.get((entry_id, shown)) if now.number == 1 else None), before)


def _head_of_sentence(p: Parsed) -> Seen:
    try:
        first = front(p)
    except NoChange:
        return p.words[0]
    if first.f and first.f.pos == "ind" and first.lemma in ("kim", "api"):
        return next((s for s in p.words if s.index > first.index), first)
    return first


# what? to whom? where? with what?

def _participants(desk: Desk, slot: Slot) -> Iterator[Suggestion | None]:
    p = desk.parsed
    if not slot.cases or p.verb is None or is_being(p) or p.passive or slot.cases[0] == 1 or asks(p):
        return
    case = slot.cases[0]
    pool = _pool(p, slot)
    for entry in [e for e in _best(pool, p.verb.lemma) if e.id not in _there(p)][:_EACH]:
        form = words.noun(words.spec_of(entry), words.gender_of(entry), case, 1)
        yield desk.offer(form, entry, _why(entry, case, slot.question), _verb_group(p) if _next_to_the_verb(p, slot) else _before_object(p))


def _next_to_the_verb(p: Parsed, slot: Slot) -> bool:
    """The object, and where one goes. But gurum praSnam pfcCati, jalam gfham nayati: whom and what come first."""
    return slot.cases[0] == 2 and not (slot.role == "object" and p.verb.id in (*pairs.TWO_OBJECTS, "nI.v1"))


def _pool(p: Parsed, slot: Slot) -> tuple[str, ...]:
    """What may stand in this place, for this doer."""
    doer, verb = p.subject[0].head if p.subject else None, p.verb.id
    if doer and living(doer) and not _is_person(doer):
        return _for_an_animal(doer, slot, verb)
    if slot.role in ("object", "content") and slot.cases[0] == 2:
        return _objects(p, slot, verb)
    if slot.role == "place":
        return _goals(p, verb) if slot.cases[0] == 2 else pairs.PLACES.get(verb, ())
    if slot.role == "recipient":
        return pairs.RECEIVERS if verb in pairs.TAKE_A_RECEIVER else ()
    return pairs.MEANS.get(verb, ()) if slot.role == "instrument" else ()


def _objects(p: Parsed, slot: Slot, verb: str) -> tuple[str, ...]:
    """Beside a first object only a person for a thing or a thing for a person, with the few verbs that take both."""
    there = {living(o.head) for o in p.others if o.case == 2 and not is_time(o.head) and not (verb == "nI.v1" and places.is_somewhere(o.head))}
    if verb in pairs.TWO_OBJECTS:
        persons, things = pairs.TWO_OBJECTS[verb]
        whom = slot.role == "object"
        return () if there & {None, whom} else persons if whom else things
    return pairs.OBJECTS.get(verb, pairs.GOALS.get(verb, ())) if not there else ()


def _goals(p: Parsed, verb: str) -> tuple[str, ...]:
    there = [o.head for o in p.others if o.case == 2 and not is_time(o.head)]
    if bool(there) != (verb in pairs.OBJECTS) or any(places.is_somewhere(s) for s in there):
        return ()                                            # one leads something somewhere, and goes to one place
    return pairs.GOALS.get(verb, ())


def _for_an_animal(doer: Seen, slot: Slot, verb: str) -> tuple[str, ...]:
    if slot.role == "object":
        return pairs.FOOD_OF.get(doer.id, ()) if verb in ("KAd.v1", "Bakz.v10") else _nothing_but(verb)
    if slot.role == "place" and slot.cases[0] == 7 and verb in ("vas.v1", "ni-vas.v1", "prati-vas.v1", "sTA.v1", "upa-viS.v6"):
        return pairs.HOME_OF.get(doer.id, ())
    return ("vana.n",) if slot.role == "place" and verb == "gam.v1" else ()


def _nothing_but(verb: str) -> tuple[str, ...]:
    return ("jala.n",) if verb == "pA.v1" else ()


def _verb_group(p: Parsed) -> Seen:
    """The verb, or "not" and the manner words right before it."""
    first = p.verb
    for s in reversed([s for s in p.words if s.index < p.verb.index]):
        entry = entry_of(s)
        little = s.f and s.f.pos == "ind" and not s.krt and entry and (s.lemma in ("na", "mA") or order.spot(entry, False) == "before_verb")
        if not little and not s.adverb or s.lemma in GOVERNING:
            break
        first = s
    return first


def _before_object(p: Parsed) -> Seen:
    objects = [s for o in p.others if o.case == 2 for s in [*o.words(), *o.owners]]
    return min([*objects, _verb_group(p)], key=lambda s: s.index)


# what kind of?

def _adjectives(desk: Desk) -> Iterator[Suggestion | None]:
    near = _noun_to_describe(desk)
    if near is None:
        return
    f, name = near.head.f, near.head.analysis.lemma
    for entry in _best(pairs.ADJECTIVES.get(near.head.id, ()), near.head.lemma)[:_EACH]:
        form = words.noun(words.spec_of(entry), f.gender or "m", f.case, f.number)
        gloss = words.gloss(entry.id)
        why = bi(f"“{gloss.hi}”: “{name.deva}” जैसा ही रूप: {GENDERS[f.gender or 'm'].hi}, {CASES[f.case].hi}, {NUMBERS[f.number].hi}।",
                 f"“{gloss.en}”, in the same form as {name.iast}: {GENDERS[f.gender or 'm'].en}, {CASES[f.case].en}, {NUMBERS[f.number].en}.")
        yield desk.offer(form, entry, why, near.head)


def _noun_to_describe(desk: Desk) -> Phrase | None:
    """The noun nearest to the cursor, unless something is said of it already: jalam SItalam asti wants no "hot"."""
    p = desk.parsed
    said = any(q.head.f.pos == "adj" for q in p.predicate)
    nouns = [q for q in [*([] if said else p.subject), *p.predicate, *p.others] if q.head.f.pos == "n" and not is_time(q.head)]
    near = min(nouns, key=lambda q: max(q.head.start - desk.cursor, desk.cursor - q.head.end, 0), default=None)
    if near is None or any(s.f.pos == "adj" or s.lemma == "kim" for s in near.beside):
        return None
    return near


# when? where? how?

def _adverbs(desk: Desk, open_slots: dict[str, Slot]) -> Iterator[Suggestion | None]:
    p = desk.parsed
    if p.verb is None:
        return
    if "time" in open_slots:
        yield from _little(desk, _times(p), places.MORE["time"], _head_of_sentence(p))
    if asks(p):
        return
    if "place" in open_slots:
        yield from _little(desk, _heres(p), places.MORE["place"], _head_of_sentence(p))
    if "manner" in open_slots:
        yield from _little(desk, _ways(p), places.MORE["manner"], p.little("na", "mA") or p.verb)


def _times(p: Parsed) -> tuple[str, ...]:
    """Every day only for what is done every day; with "is" only today, and only for what passes: tired, happy."""
    now, verb = state(p), p.verb.id
    tense = "past" if now.krt in ("ta", "tavat") or now.lakara == "lan" else now.lakara or ""
    today = pairs.TODAY.get(tense, "adya.ind")
    if is_being(p):
        return (today,) if any(q.head.id in pairs.PASSING for q in p.predicate) else ()
    if verb not in pairs.DAILY | pairs.ALWAYS | pairs.LASTING:
        return ()
    if asks(p) or now.negative or tense == "lrt":
        return (today,)
    if tense == "past":
        return ("tadA.ind",) if verb in pairs.LASTING else (today, "tadA.ind")
    if verb in pairs.LASTING:
        return ("idAnIm.ind",)
    often = "sadA.ind" if verb in pairs.ALWAYS else "pratidinam.ind"
    return ("idAnIm.ind", often) if tense == "lot" else (today, often)


def _ways(p: Parsed) -> tuple[str, ...]:
    """Sanskrit can be spoken slowly, the truth cannot."""
    said = [o.head for o in p.others if o.case == 2]
    fits = p.verb.id != "vad.v1" or all("language" in places.topics(s) for s in said)
    return pairs.HOW.get(p.verb.id, ()) if fits else ()


def _heres(p: Parsed) -> tuple[str, ...]:
    if is_being(p):
        owned = any(q.owners for q in p.subject) or any(o.case == 6 for o in p.others)
        return pairs.ANYWHERE if p.subject and not p.predicate and not owned else ()
    return pairs.HERE.get(p.verb.id, pairs.ANYWHERE if p.verb.id in pairs.PLACES else ())


def _links(desk: Desk) -> Iterator[Suggestion | None]:
    """A linking word, when another sentence stands before this one."""
    p = desk.parsed
    first = entry_of(p.words[0])
    if desk.span[0] == min(s.start for s in desk.reading.sentences) or first and order.spot(first, False) == "first" or p.little("tu", "hi"):
        return
    for entry_id, name in pairs.LINKS.items():
        entry = words.entry(entry_id)
        why = bi(f"“{name.hi}”: पिछले वाक्य से जोड़ता है। यह शब्द कभी नहीं बदलता।", f"“{name.en}” links this to the sentence before. This word never changes.")
        yield desk.offer(words.unchanging(entry), entry, why, p.words[0])


def _little(desk: Desk, ids: Iterable[str], question: Bi, before: Seen) -> Iterator[Suggestion | None]:
    for entry in (words.entry(i) for i in ids if i not in _there(desk.parsed)):
        name = words.gloss(entry.id)
        why = bi(f"“{name.hi}”: {question.hi} यह शब्द कभी नहीं बदलता।", f"“{name.en}” answers “{question.en}”. This word never changes.")
        yield desk.offer(words.unchanging(entry), entry, why, before)

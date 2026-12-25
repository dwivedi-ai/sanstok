"""The places of a sentence as questions, and which word answers each."""

from __future__ import annotations

from collections.abc import Iterator

from .. import library
from ..contracts import Bi, Frame, Slot
from . import order, pairs
from .errors import CannotBuild
from .parse import Parsed, Phrase, Seen, entry_of, is_time, living, verb_id
from .roles import ANYWHERE, choose
from .verbal import is_being
from .wording import bi

_SAY_ALL = frozenset({"namas", "svasti", "svAhA", "alam", "Dik"})
DOES = bi("क्या करता है?", "does what?")
WHO = bi("कौन? क्या?", "who? what?")
IS = bi("कैसा है, क्या है?", "what is he, she or it like?")
MORE = {"time": bi("कब?", "when?"), "place": bi("कहाँ?", "where?"), "instrument": bi("किस चीज़ से?", "with what?"), "manner": bi("कैसे?", "how?")}


def slots(p: Parsed) -> list[Slot]:
    """What the verb asks for, then what any sentence may have."""
    if p.verb is None:
        return _without_verb(p)
    listed = frames(p)
    taken: set[int] = set()
    found = []
    for frame in listed:
        word = _fills(p, frame, taken)
        if word is not None:
            taken.add(word)
        found.append(Slot(role=frame.role, question=_question(p, frame, word), cases=frame.cases, required=frame.required, filled_by=word))
    found.append(Slot(role="verb", question=DOES, cases=[], required=True, filled_by=p.verb.index))
    found = [s for s in found if not _seldom(p, s, found)]
    return [*found, *_general(p, {s.role for s in found}, taken)]


def _seldom(p: Parsed, slot: Slot, slots: list[Slot]) -> bool:
    """A second object that only a few verbs take ("cooks food out of rice"), and nobody is waiting for. And "whose?" where
    something is said of the subject: "I am hungry" has no owner."""
    if slot.role == "relation" and slot.filled_by is None and p.predicate:
        return True
    return (slot.role == "content" and slot.cases[0] == 2 and slot.filled_by is None and not slot.required
            and p.verb.id not in pairs.TWO_OBJECTS and any(s.role == "object" for s in slots))


def _question(p: Parsed, frame: Frame, word: int | None) -> Bi:
    """patre liKati answers "on what?", but gfhe liKati "where?"."""
    on_what = frame.role == "place" and frame.cases[0] == 7 and frame.question.hi == "किस पर?"
    filled = next((s for s in p.words if s.index == word), None)
    return MORE["place"] if on_what and filled and filled.id not in pairs.SURFACES else frame.question


def _suits(p: Parsed, frame: Frame, head: Seen) -> bool:
    """Verbs with two objects have both in one case: a person is asked, a question is asked; a thing is led, to a village."""
    if p.verb.id in pairs.TWO_OBJECTS and frame.role in ("object", "content"):
        return living(head) is not (frame.role == "content")
    if p.verb.id == "nI.v1" and frame.role in ("object", "place") and head.case == 2:
        return is_somewhere(head) == (frame.role == "place")
    return True


def topics(seen: Seen) -> set[str]:
    entry = entry_of(seen)
    return set(entry.topics) if entry else set()


def is_somewhere(seen: Seen) -> bool:
    return "places" in topics(seen) or seen.id == "gfha.n"


def _without_verb(p: Parsed) -> list[Slot]:
    subject = p.subject[0].head.index if p.subject else None
    said = p.predicate[0].head.index if p.predicate else None
    slots = [Slot(role="agent", question=WHO, cases=[1], required=True, filled_by=subject)]
    if said is not None:
        slots.append(Slot(role="predicate", question=IS, cases=[1], required=True, filled_by=said))
    slots.append(Slot(role="verb", question=DOES, cases=[], required=said is None and not says_all(p)))
    return slots


def says_all(p: Parsed) -> bool:
    """Whole without a verb: devAya namaH (2.3.16), tasya nAma devadattaH."""
    naming = p.little("nAma") is not None and bool(p.subject) and bool(p.subject[0].owners)
    return naming or any(s.lemma in _SAY_ALL for s in p.words)


def frames(p: Parsed) -> list[Frame]:
    """The frames that hold beside this verb form, for the meaning that fits the words best. One slot for each role and question."""
    roles = _roles(p)
    try:
        one, _ = choose(verb_id(p.verb), roles, "active")
    except CannotBuild:
        return []
    listed = library.frames(p.verb.id, derived=p.verb.f.derived or None, voice="passive" if p.passive else "active")
    wanted = [(f.role, f.question.en) for f in one.frames]
    found = {}
    for f in listed:
        key = (f.role, f.question.en)
        extra = f.role == "other" and not f.required or p.verb.id == "kf.v8" and f.role == "instrument" and not p.little("kim")   # kim Danena: "what use?"
        if (key in wanted or f.role == "agent") and f.status != "attested" and f.role not in found and not extra:
            found[f.role] = f
    return list(found.values())


def _roles(p: Parsed) -> list[str]:
    """Which places seem to be filled, judged by case alone."""
    of_case = {2: "object", 4: "recipient", 5: "source", 7: "place"}
    return [of_case[o.case] for o in p.others if o.case in of_case and not is_time(o.head)] + (["content"] if p.predicate else [])


def _fills(p: Parsed, frame: Frame, taken: set[int]) -> int | None:
    if frame.role in ("place", "source") and (little := _little_word(p, frame.role)):
        return little.index                                   # kutra gacCasi, tatra gacCAmi
    role, cases = frame.role, [1, *frame.cases] if p.passive and frame.role == "content" else frame.cases   # tvayA satyam uktam
    if role in ("object", "content") and (wish := next((s for s in p.words if s.krt == "tum"), None)):
        return wish.index                                     # paWitum icCati: to read is what he wants
    pool: list[Phrase] = p.subject + p.others if role != "content" or 1 not in cases or p.passive else p.predicate
    for one in pool:
        subject = one in p.subject
        if one.head.index in taken or one.case not in cases or is_time(one.head) and role != "time" or not _suits(p, frame, one.head):
            continue
        if not p.passive and subject != (role == "agent") and one.case == 1 and one not in p.predicate:
            continue
        return one.head.index
    return None


def _general(p: Parsed, there: set[str], taken: set[int]) -> Iterator[Slot]:
    """Places any sentence may have."""
    for role in ("time", "place", "instrument", "manner"):
        if role in there or role == "instrument" and is_being(p):
            continue
        yield Slot(role=role, question=MORE[role], cases=list(ANYWHERE.get(role, ())[:1]), required=False, filled_by=_adverbial(p, role, taken))


def _adverbial(p: Parsed, role: str, taken: set[int]) -> int | None:
    if word := _little_word(p, role):
        return word.index
    case = {"time": 7, "place": 7, "instrument": 3}.get(role)
    return next((o.head.index for o in p.others if o.case == case and o.head.index not in taken and is_time(o.head) == (role == "time")), None)


_FROM = frozenset({"kutas", "tatas", "atas", "itas"})
_ASKED = {"time": ("kadA",), "place": ("kutra", "kva"), "source": ("kutas",), "manner": ("kaTam",)}


def _little_word(p: Parsed, role: str) -> Seen | None:
    """The unchanging word that answers this question or asks it: atra, adya, SIGram; kutra, kadA."""
    if word := p.little(*_ASKED.get(role, ())):
        return word
    topic = {"time": "time", "place": "places", "manner": "manner"}.get(role)
    for s in p.words:
        entry = entry_of(s)
        if role == "manner" and s.adverb:
            return s
        if s.f and s.f.pos == "ind" and entry and topic in entry.topics and s.lemma not in _FROM and order.spot(entry, False) != "first":
            return s
    return None

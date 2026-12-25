"""Changes that begin at the verb: time, "not", question, passive and back."""

from __future__ import annotations

from collections.abc import Callable

from ..contracts import Lakara
from . import order, say, words
from .agreement import Agrees
from .draft import Draft
from .parse import WITH, Parsed, Phrase, Seen, entry_of, is_time, living, verb_id
from .respell import NoChange, State, agree_line, phrase, pronoun, set_verb, state, tense_line
from .roles import frame_sets
from .wording import bi

Make = Callable[[Draft, Parsed], None]

SIMPLE: tuple[Lakara, ...] = ("lat", "lan", "lrt", "lot", "vidhilin")
BE = frozenset({"as.v2", "BU.v1"})
_THERE = BE | {"vid.v4", "vft.v1", "jan.v4"}
_ONLY_PAST = frozenset({"hyas", "parahyas", "purA"})
_ONLY_LATER = frozenset({"Svas", "paraSvas"})
_NOW = frozenset({"aDunA", "idAnIm", "samprati", "sAmpratam"})
_OTHER_SENSE = frozenset({"DAv.v1"})                         # DOta is "washed", hardly "ran"
_INNER = frozenset({"tva", "ya_absolutive", "tum"})
ASKING = frozenset({"kutra", "kadA", "kaTam", "kutas", "kimarTam", "kva", "kiyat", "kasmAt", "kati", "kIdfSa", "katara", "katama"})


def is_being(p: Parsed) -> bool:
    return p.verb is None or p.verb.id in BE


def asks(p: Parsed) -> bool:
    """A question word is there already (but ko'pi "anyone" asks nothing)."""
    follows = {s.index for s in p.words if s.lemma in ("api", "cit", "cana")}
    return any(s.lemma in ASKING or s.id == "kim.pron" and s.index + 1 not in follows for s in p.words)


# ------------------------------------------------------------------ time

def _fits_time(p: Parsed, target: str) -> bool:
    lemmas = {s.lemma for s in p.words}
    if lemmas & _ONLY_PAST:
        return target in ("lan", "tavat")
    if lemmas & _ONLY_LATER:
        return target in ("lrt", "lot", "vidhilin")
    return not (lemmas & _NOW and target in ("lan", "tavat"))


def tense(lakara: Lakara) -> Make:
    def make(draft: Draft, p: Parsed) -> None:
        now, sma = state(p), p.little("sma")
        if now.lakara == lakara and not sma or now.krt not in ("", "ta", "tavat") or not _fits_time(p, lakara):
            raise NoChange
        if lakara == "lot" and (asks(p) or p.little("kim") or now.person == 1):
            raise NoChange
        if now.lakara == "lun" and not now.negative:
            now = now.but(lakara="lan")
        if sma:
            draft.drop(sma, bi("“स्म” केवल वर्तमान काल के रूप के साथ आता है, इसलिए हटा।", "sma goes only with the present form, so it is taken out."))
        set_verb(draft, p, now.but(lakara=lakara, krt=""), tense_line(lakara))
    return make


def past_tavat(draft: Draft, p: Parsed) -> None:
    now = state(p)
    if now.voice != "active" or now.krt == "tavat" or is_being(p) or not _fits_time(p, "tavat") or p.little("sma") or p.little("mA"):
        raise NoChange
    if verb_id(p.verb) in _THERE or p.verb.f.derived or p.verb.lemma in order.FIRST_LIKED or p.verb.id in _OTHER_SENSE:
        raise NoChange
    if now.krt == "" and not p.subject:
        if now.person == 3:
            raise NoChange
        draft.add(pronoun(now.person, "m", 1, now.number), say.ADDED_PRONOUN, before=front(p), lemma="pronoun")
    why = bi("“-तवत्” वाला भूतकाल काल नहीं, संज्ञा की तरह चलता है: करने वाले का लिंग और वचन लेता है।",
             "The past in -tavat works like an adjective: it takes the gender and number of the doer.")
    if now.person < 3:
        why = say.with_note(why, bi("बोलने वाली स्त्री हो तो “-तवती” लिखिए।", "If the doer is a woman, write -tavatī."))
    set_verb(draft, p, now.but(lakara=None, krt="tavat"), why)


def front(p: Parsed) -> Seen:
    """The first word that is not a connective or someone called."""
    for s in p.words:
        entry = entry_of(s)
        opening = s.case == 8 or s.f and s.f.pos == "ind" and entry and order.spot(entry, False) == "first"
        if not opening:
            return s
    raise NoChange


# ------------------------------------------------------------------ not, question

def negative(draft: Draft, p: Parsed) -> None:
    now = state(p)
    if now.negative:
        raise NoChange
    set_verb(draft, p, now.but(negative=True), bi("मनाही में क्रिया का रूप बदल जाता है।", "Forbidding changes the form of the verb."))


def positive(draft: Draft, p: Parsed) -> None:
    now = state(p)
    if not now.negative or sum(s.lemma in ("na", "mA") and s.f.pos == "ind" for s in p.words) != 1:
        raise NoChange
    if now.lakara == "lun":
        now = now.but(lakara="lot")
    set_verb(draft, p, now.but(negative=False), tense_line(now.lakara) if now.lakara else agree_line(now))


def question(draft: Draft, p: Parsed) -> None:
    if asks(p) or p.little("kim", "kaccit", "mA") or p.words[0].lemma == "api" or state(p).lakara in ("lot", "lun"):
        raise NoChange
    draft.add(words.unchanging(words.entry("kim.ind.2")), say.KIM, before=front(p))


def statement(draft: Draft, p: Parsed) -> None:
    first = front(p)
    if first.f is None or first.f.pos != "ind" or first.lemma not in ("kim", "api"):
        raise NoChange
    draft.drop(first, bi("यह शब्द केवल प्रश्न बनाता था।", "This word only made it a question."))
    draft.end_with(".")


# ------------------------------------------------------------------ passive and back

def _plain(p: Parsed) -> None:
    """Refuse what we cannot turn round safely: a second action in the sentence, words we do not know, a predicate."""
    if p.unknown or p.predicate or is_being(p) or p.helper or p.verb.f.derived or any(s.krt in _INNER for s in p.words):
        raise NoChange
    sets = frame_sets(verb_id(p.verb))
    if verb_id(p.verb) in _THERE or not sets or sets[0].basis == "unknown":
        raise NoChange


def _object(p: Parsed) -> Phrase | None:
    """The accusative that becomes the subject; None if there is none. Refuses when two could be meant."""
    found = [o for o in p.others if o.case == 2 and not is_time(o.head)]
    if any(s.lemma in ("prati", "vinA", "pari", "anu", "yAvat", "paritas", "aBitas", "uBayatas", "sarvatas") for s in p.words):
        raise NoChange
    if not found:
        return None
    sets = [s for s in frame_sets(verb_id(p.verb)) if s.passive]
    if not sets:
        raise NoChange
    if len(found) == 1:
        return found[0]
    persons = [o for o in found if living(o.head) is True]
    things = [o for o in found if living(o.head) is False]
    asked = {sets[0].frames[i].role for i in sets[0].passive}
    roles = {f.role for f in sets[0].frames if 2 in f.cases}
    if len(found) == 2 and len(persons) == len(things) == 1 and asked == {"object"} and "content" in roles:
        return persons[0]
    raise NoChange


def passive(draft: Draft, p: Parsed) -> None:
    _plain(p)
    now, goal = state(p), _object(p)
    if goal is None:
        return _impersonal(draft, p, now)
    if now.voice != "active" or now.krt not in ("", "tavat", "ta") or now.lakara not in (None, *SIMPLE) or now.negative and now.lakara == "lot":
        raise NoChange
    _doer_aside(draft, p, now)
    phrase(draft, goal, bi("ज़ोर अब उस पर है जिस पर काम होता है, इसलिए वह प्रथमा विभक्ति में।",
                           "The stress is now on what the action falls on, so it takes the nominative."), case=1)
    agrees = Phrase(goal.head).agrees()
    set_verb(draft, p, _turned(now, agrees, "passive"), bi("कर्मवाच्य: क्रिया अब कर्म के साथ चलती है, करने वाले के साथ नहीं।",
                                                           "Passive: the verb now follows what is acted on, not the doer."))


def _turned(now: State, agrees: Agrees, voice: str) -> State:
    return now.but(voice=voice, person=agrees.person, number=agrees.number, gender=agrees.gender, krt="ta" if now.krt else "")


_BY = bi("कर्मवाच्य और भाववाच्य में करने वाला तृतीया विभक्ति (“के द्वारा”) में आता है।", "In the passive the doer takes the instrumental, the “by” case.")


def _doer_aside(draft: Draft, p: Parsed, now: State) -> None:
    if p.joiner == "vA" or any(living(q.head) is False for q in p.subject):
        raise NoChange
    if p.done_by():
        raise NoChange                                        # two "by" words would be confused
    for one in p.subject:
        phrase(draft, one, _BY, case=3)
    if not p.subject:
        if now.person == 3:
            raise NoChange
        draft.add(pronoun(now.person, "m", 3, now.number), _BY, before=front(p), lemma="pronoun")


def _impersonal(draft: Draft, p: Parsed, now: State) -> None:
    if any(f.required and f.role in ("object", "content") for s in frame_sets(verb_id(p.verb)) for f in s.frames):
        raise NoChange                                        # what is eaten was not said, so we do not turn it round
    if now.voice != "active" or now.krt not in ("", "tavat", "ta") or now.lakara not in (None, *SIMPLE) or now.negative and now.lakara == "lot":
        raise NoChange
    if p.verb.lemma in order.FIRST_LIKED or any(living(q.head) is not True and (q.head.f.pos != "pron" or q.head.f.gender == "n") for q in p.subject):
        raise NoChange
    _doer_aside(draft, p, now)
    set_verb(draft, p, _turned(now, Agrees(3, 1, "n"), "impersonal"), bi(
        "भाववाच्य: कर्म नहीं है, इसलिए क्रिया केवल काम बताती है और सदा “वह, एक” वाले रूप में रहती है।",
        "Impersonal: there is no object, so the verb only states the action and always keeps the form for “it, one”."))


def active(draft: Draft, p: Parsed) -> None:
    _plain(p)
    now = state(p)
    doers = [o for o in p.others if o.case == 3 and living(o.head) is not False]
    if now.voice == "active" or len(doers) != 1 or now.krt not in ("", "ta") or now.lakara not in (None, *SIMPLE) or p.joiner == "vA" or p.little("ca"):
        raise NoChange
    if p.little(*WITH, "alam") or len(p.subject) > 1 or any(o.case == 2 and not is_time(o.head) for o in p.others):
        raise NoChange
    doer = doers[0]
    phrase(draft, doer, bi("करने वाला फिर मुख्य है, इसलिए प्रथमा विभक्ति में।", "The doer is the main word again, so it takes the nominative."), case=1)
    for one in p.subject:
        if not any(2 in f.cases for s in frame_sets(verb_id(p.verb)) for f in s.frames):
            raise NoChange
        phrase(draft, one, bi("जिस पर काम होता है वह फिर द्वितीया विभक्ति में।", "What the action falls on goes back to the accusative."), case=2)
    agrees = Phrase(doer.head).agrees()
    new = now.but(voice="active", person=agrees.person, number=agrees.number, gender=agrees.gender, krt="tavat" if now.krt else "")
    set_verb(draft, p, new, bi("कर्तृवाच्य: क्रिया फिर करने वाले के साथ चलती है।", "Active: the verb follows the doer again."))

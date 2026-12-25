"""Changes that bring in a second action: having someone do it, and two short sentences made into one."""

from __future__ import annotations

from . import order, words
from .draft import Draft
from .errors import CannotBuild
from .parse import Parsed, Phrase, Seen, entry_of, is_time, living, verb_id
from .respell import NoChange, State, phrase, pronoun, set_verb, state
from .roles import frame_sets, place
from .verbal import BE, SIMPLE
from .wording import bi

_THEN = frozenset({"tatas", "tadA", "aTa", "anantaram", "tadanantaram", "paScAt"})
_OWN_CAUSATIVE = frozenset({"BI", "smi", "smf"})             # two causatives, by sense: BAyayati or BIzayate (1.3.68), smarayati or smArayati
_INNER = frozenset({"tva", "ya_absolutive", "tum"})


def causative(draft: Draft, p: Parsed) -> None:
    """bAlakaH pacati -> saH bAlakena pAcayati."""
    now = state(p)
    if p.verb is None or not p.verb.finite or now.voice != "active" or now.lakara not in SIMPLE or p.verb.f.derived or p.unknown:
        raise NoChange
    if len(p.subject) != 1 or living(p.subject[0].head) is False or p.verb.id in BE or p.predicate or any(s.krt in _INNER for s in p.words):
        raise NoChange
    if now.lakara == "lot" or p.verb.lemma in _OWN_CAUSATIVE or p.subject[0].head.id in ("kim.pron", "kaScit.pron"):
        raise NoChange
    objects = [o for o in p.others if o.case == 2 and not is_time(o.head)]
    if len(objects) > 1 or any(o.case in (3, 4) for o in p.others):
        raise NoChange
    causee, spec = p.subject[0], words.verb(f"{p.verb.id}:causative")[1]
    phrase(draft, causee, bi("जिससे काम करवाया जाए, उसकी विभक्ति क्रिया के अर्थ पर चलती है: जाना, जानना, खाना-पीना, पढ़ना और बिना कर्म वाली क्रियाओं में द्वितीया, बाक़ी में तृतीया।",
                             "The case of the one made to act depends on the verb: the accusative with going, knowing, eating, reciting and verbs without an object, the instrumental with the rest."),
           case=_causee_case(p, objects))
    causer = 1 if causee.head.lemma == "tad" else 3
    if causer == 1 and any(s.lemma == "asmad" for s in p.words):
        raise NoChange
    draft.add(pronoun(causer, "m", 1, 1), bi("काम करवाने वाला नया करने वाला है। यहाँ कोई भी नाम रखिए।", "The one who has it done is a new doer. Put any name here."),
              before=causee.words()[0] if not causee.owners else causee.owners[0], lemma="pronoun")
    new = State(now.lakara, "", causer, 1, "m", "active", now.negative)
    set_verb(draft, p, new, bi("“करवाना” वाला रूप, और क्रिया नए करने वाले के साथ।", "The form for having it done; the verb follows the new doer."), spec)


def _causee_case(p: Parsed, objects: list[Phrase]) -> int:
    wanted = f"{verb_id(p.verb)}:causative"
    sets = frame_sets(wanted)
    if not sets or sets[0].basis == "unknown" or any(f.status == "disputed" for f in sets[0].frames):
        raise NoChange
    roles = {"causee": None}
    if objects:
        plain = [f.role for s in frame_sets(verb_id(p.verb)) for f in s.frames if 2 in f.cases and f.role != "agent"]
        roles["place" if plain[:1] == ["place"] else "object"] = None
    try:
        _, placed = place(wanted, roles, "active")
    except CannotBuild as no:
        raise NoChange from no
    if any(r != "causee" and placed[r].case != 2 for r in roles):
        raise NoChange
    return placed["causee"].case


# ------------------------------------------------------------------ having done

def having_done(draft: Draft, first: Parsed, second: Parsed) -> None:
    """bAlakaH vanaM gacCati. saH siMhaM paSyati. -> bAlakaH vanaM gatvA siMhaM paSyati."""
    a, b = state(first), state(second)
    if first.unknown or second.unknown or first.verb is None or second.verb is None or a.negative or first.verb.id in BE:
        raise NoChange
    if a.voice != "active" or b.voice != "active" or _time(a) != _time(b) or first.predicate or first.little("sma") or second.little("sma"):
        raise NoChange
    if second.predicate and second.verb.id != "BU.v1":
        raise NoChange                                        # taM dfzwvA prasannaH aBavam: became glad, but not: gatvA CAtraH asti
    if len(first.subject) > 1 or len(second.subject) > 1 or not _same_doer(first, second, a, b):
        raise NoChange
    if any(s.lemma in ("kim", "kutra", "kadA", "api") for s in first.words) or first.helper or second.helper:
        raise NoChange
    spec = first.verb.analysis.verb
    kind = "ya_absolutive" if spec.prefixes else "tva"
    line = bi("पहला काम “करके” वाले रूप में: यह कभी नहीं बदलता, और काल मुख्य क्रिया बताती है।",
              "The first action takes the “having done” form: it never changes, and the main verb shows the time.")
    draft.put(first.verb, words.fixed(spec, kind), line, 0)
    draft.drop_marks_between(0, 1)
    for s in _spare(second):
        draft.drop(s, bi("दोनों काम एक ही के हैं, इसलिए उसे दोबारा कहने की ज़रूरत नहीं।", "The same person does both, so the subject is not repeated.")
                   if s.case else bi("“करके” से क्रम पता चल जाता है।", "“Having done” already shows the order."), 1)


def _time(s: State) -> str:
    return "past" if s.krt in ("ta", "tavat") or s.lakara == "lan" else s.lakara or s.krt


def _same_doer(first: Parsed, second: Parsed, a: State, b: State) -> bool:
    if (a.person, a.number) != (b.person, b.number):
        return False
    if not second.subject:
        return True
    if not first.subject:
        return False
    one, two = first.subject[0], second.subject[0]
    if two.beside or two.owners:
        return False
    if two.head.lemma == one.head.lemma or two.head.text == one.head.text:
        return True
    return two.head.lemma == "tad" and Phrase(two.head).agrees().gender == Phrase(one.head).agrees().gender


def _spare(second: Parsed) -> list[Seen]:
    """What the second sentence no longer needs: its subject and "then". Another connective means another relation."""
    spare = [s for q in second.subject for s in q.words()]
    for s in second.words:
        entry = entry_of(s)
        if s.f.pos != "ind" or s.krt or entry is None:
            continue
        if s.lemma in _THEN and s.index <= 1:
            spare.append(s)
        elif order.spot(entry, False) in ("first", "second"):
            raise NoChange
    return sorted(spare, key=lambda s: s.index)

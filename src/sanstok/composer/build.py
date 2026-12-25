"""Meaning to sentence."""

from __future__ import annotations

from dataclasses import dataclass, field

from .. import sandhi
from ..contracts import Built, Entry, Number, Part, Person, SentenceSpec, Style, VerbSpec, Voice, sa
from . import order, say, words
from .agreement import Agrees
from .errors import CannotBuild
from .phrase import Group, Member, Piece, flags_of, ind_flags, member, ruled, spell
from .roles import Placed, frame_sets, place, split_id, ta_tells_doer
from .wording import bi

_BE = frozenset({"as.v2", "BU.v1"})
_THERE = _BE | {"vid.v4", "vft.v1"}
_DUTY = frozenset({"tavya", "aniya", "ya_gerundive"})
_PAST = frozenset({"ta", "tavat"})
_HELPER = {"lan": "lan", "lrt": "lrt", "vidhilin": "vidhilin"}


@dataclass
class Clause:
    """The request, sorted out: who does what, in which voice."""
    verb_id: str
    spec: SentenceSpec
    entry: Entry
    how: VerbSpec
    voice: Voice
    tells_doer: bool                                          # the verb agrees with the doer
    groups: list[Group]
    predicate: Group | None = None
    address: Group | None = None
    adverbs: list[Entry] = field(default_factory=list)
    placed: dict[str, Placed] = field(default_factory=dict)
    pada: str | None = None
    pronoun_added: bool = False

    def group(self, role: str) -> Group | None:
        return next((g for g in self.groups if g.role == role), None)

    @property
    def subject(self) -> Group | None:
        return next((g for g in self.groups if self.placed.get(g.role) and self.placed[g.role].subject), None)

    @property
    def agrees(self) -> Agrees | None:
        """What the verb agrees with; None for an impersonal verb."""
        if self.voice == "impersonal":
            return None
        if self.subject:
            return self.subject.agrees()
        return Agrees(self.spec.person, 1, "m", None)


def build(spec: SentenceSpec, style: Style = "lasting") -> Built:
    """Turn a meaning into a sentence, with one plain line per word. Raises `CannotBuild` when there is none we can vouch for.

    `Part.role` is a role of the verb's frame (agent, object, recipient ...) or one of: instrument, recipient, source,
    place, time, companion (with any verb); causee (who is made to act, with a causative); predicate (what the subject is);
    address (who is called); `of:<role>` (whose). Parts with the same role are joined by "and". After a colon may follow
    `f`, `m`, `n` for the gender of a pronoun, and `or` to join by "or". A causative is asked for as "pac.v1:causative".
    Little words that belong to a noun (api, eva, saha, vinA) are given among its `adjectives`.
    """
    clause = _sort(spec)
    pieces = _in_order(clause, style)
    linked = sandhi.link([p.form.text.slp1 for p in pieces], [p.flags for p in pieces], style)
    return Built(text=sa(linked.text), words=[p.form for p in pieces], why=[p.why for p in pieces])


# ------------------------------------------------------------------ sorting out the request

def _sort(spec: SentenceSpec) -> Clause:
    entry, how = words.verb(spec.verb)
    groups, predicate, address = _groups(spec.parts, copula=split_id(spec.verb)[0] in _BE)
    adverbs = [words.entry(a) for a in spec.adverbs]
    voice, tells_doer = _voice(spec, how, groups)
    clause = Clause(spec.verb, spec, entry, how, voice, tells_doer, groups, predicate, address, adverbs)
    _give_pronoun(clause)
    _add_with(clause)
    if groups:
        one, clause.placed = place(spec.verb, {g.role: g.insisted for g in clause.groups}, voice)
        clause.pada = one.pada
    _refuse(clause)
    return clause


def _groups(parts: list[Part], copula: bool) -> tuple[list[Group], Group | None, Group | None]:
    found: dict[str, Group] = {}
    owners: list[tuple[str, Member]] = []
    for part in parts:
        role, *extra = part.role.split(":")
        if role == "of":
            target, *extra = extra or ["agent"]
            owners.append((target, member(part, _gender(extra))))
            continue
        role = "predicate" if role == "content" and copula else role
        one = member(part, _gender(extra) or _neuter_question(part, role))
        group = found.setdefault(role, Group(role, [], insisted=part.case))
        group.members.append(one)
        if "or" in extra:
            group.joiner = "vA"
    for target, one in owners:
        if target not in found:
            raise CannotBuild("“किसका” बताने वाला शब्द किसी संज्ञा के साथ होना चाहिए; वह संज्ञा नहीं मिली।",
                              "A word that says “whose” must belong to a noun, and that noun is missing.")
        found[target].owners.append(one)
    predicate, address = found.pop("predicate", None), found.pop("address", None)
    return list(found.values()), predicate, address


def _gender(extra: list[str]) -> str:
    return next((x for x in extra if x in ("m", "f", "n")), "")


def _neuter_question(part: Part, role: str) -> str:
    """"What does he read?" kim; "who?" is the masculine."""
    return "n" if part.entry_id == "kim.pron" and role in ("object", "content", "predicate", "instrument") else ""


def _voice(spec: SentenceSpec, how: VerbSpec, groups: list[Group]) -> tuple[Voice, bool]:
    """The voice, and whether the verb agrees with the doer."""
    has_object = any(g.role in ("object", "content") for g in groups)
    if spec.krt is None:
        if spec.voice == "passive" and not groups:
            raise CannotBuild("कर्मवाच्य के लिए बताइए कि काम किस पर हुआ।", "For the passive, say what the action falls on.")
        return spec.voice, spec.voice == "active"
    if spec.krt == "tavat":
        if spec.voice != "active":
            raise CannotBuild("“-तवत्” वाला रूप सदा करने वाले के साथ चलता है। कर्मवाच्य के लिए “-त” वाला रूप लीजिए।",
                              "The form in -tavat always goes with the doer. For the passive take the form in -ta.")
        return "active", True
    if spec.krt == "ta":
        if spec.voice == "active" and ta_tells_doer(spec.verb, how.root, how.prefixes):
            return "active", True
    elif spec.krt not in _DUTY:
        raise CannotBuild("यह रूप अकेले वाक्य की क्रिया नहीं बन सकता। साथ में एक मुख्य क्रिया चाहिए।",
                          "This form cannot be the verb of a sentence by itself. It needs a main verb beside it.")
    if spec.voice == "impersonal":
        return "impersonal", False
    goal = any(g.role == "place" and g.insisted in (None, 2) for g in groups) and _reaches(spec.verb)
    return ("passive" if has_object or goal else "impersonal"), False


def _reaches(verb_id: str) -> bool:
    """grAmaH gantavyaH: the place one goes to can be the subject."""
    return any(s.frames[i].role == "place" for s in frame_sets(verb_id) for i in s.passive)


def _give_pronoun(clause: Clause) -> None:
    """gataH alone does not show "I" or "you"."""
    spec = clause.spec
    if spec.krt and clause.voice == "active" and spec.person != 3 and not clause.group("agent"):
        pronoun = "asmad.pron" if spec.person == 1 else "yuzmad.pron"
        clause.groups.append(Group("agent", [member(Part(role="agent", entry_id=pronoun))]))
        clause.pronoun_added = True


def _add_with(clause: Clause) -> None:
    """"With" is saha, unless the verb cannot do without a companion: ratnaM ratnena saMgacCate."""
    group = clause.group("companion")
    if group is None or any(f.role == "companion" and f.required for one in frame_sets(clause.verb_id) for f in one.frames):
        return
    if not any(m.governor for m in group.members):
        group.members[-1].governor = words.entry("saha.ind")


def _refuse(clause: Clause) -> None:
    spec = clause.spec
    if spec.krt and spec.lakara != "lat" and spec.lakara not in _HELPER:
        raise CannotBuild("इस रूप के साथ यह काल नहीं आता।", "This tense does not go with that form of the verb.")
    if clause.predicate and split_id(clause.verb_id)[0] not in _BE:
        raise CannotBuild("“क्या है” बताने वाला शब्द “होना” क्रिया (अस्, भू) के साथ आता है।", "A word that says what someone is needs a verb of being (as, bhū).")
    if clause.predicate and clause.voice == "impersonal" and not spec.krt:
        raise CannotBuild("इस वाक्य का भाववाच्य हम नहीं बनाते।", "We do not make the impersonal of this sentence.")
    if clause.predicate and spec.krt in _PAST:
        raise CannotBuild("“था” कहने के लिए भूतकाल का साधारण रूप लीजिए: आसीत्।", "To say “was”, use the plain past: āsīt.")
    if spec.lakara == "lit" and clause.agrees and clause.agrees.person == 1:
        raise CannotBuild("यह भूतकाल उन घटनाओं के लिए है जो बोलने वाले ने नहीं देखीं, इसलिए “मैं” के साथ नहीं आता।",
                          "This past is for events the speaker did not see, so it is not used with “I”.")


# ------------------------------------------------------------------ putting the words in order

def _in_order(clause: Clause, style: Style) -> list[Piece]:
    spots: dict[str, list[Piece]] = {k: [] for k in ("first", "second", "question", "head", "before_verb", "after_verb")}
    for word in clause.adverbs:
        _adverb(clause, word, spots)
    ranked = sorted(((_rank(clause, g), n, g) for n, g in enumerate(clause.groups)), key=lambda r: r[:2])
    asked = next((g for _, _, g in ranked if g.asks), None)   # kaH kiM karoti: only the first question word moves
    phrases = [(rank, _spelled(clause, g)) for rank, _, g in ranked if g is not asked]
    question = (_spelled(clause, asked) if asked else []) + spots["question"]
    if clause.spec.question and not question and not (clause.predicate and clause.predicate.asks):
        question = [_yes_no(style)]
    body = [*question, *(p for r, ps in phrases if r == order.HEAD for p in ps), *spots["head"],
            *(p for r, ps in phrases if r != order.HEAD for p in ps), *_ending(clause, spots["before_verb"]), *spots["after_verb"]]
    first_phrase = _first_phrase(question, spots["head"], phrases, body)
    body[first_phrase:first_phrase] = spots["second"]
    return [*spots["first"], *_called(clause), *body]


def _spelled(clause: Clause, group: Group) -> list[Piece]:
    being = split_id(clause.verb_id)[0] in _BE and group.role == "agent" and clause.voice == "active"
    pieces = spell(group, clause.placed[group.role], "topic" if being else "")
    if clause.pronoun_added and group.role == "agent":
        return [Piece(p.form, say.with_note(p.why, say.ADDED_PRONOUN), p.flags) for p in pieces]
    return pieces


def _first_phrase(question: list[Piece], head: list[Piece], phrases: list[tuple[float, list[Piece]]], body: list[Piece]) -> int:
    """Where tu, hi, ca may stand: after the first phrase, and never at the very beginning."""
    if question:
        return 1
    timed = [ps for r, ps in phrases if r == order.HEAD]
    if timed:
        return len(timed[0])
    if head:
        return 1
    return len(phrases[0][1]) if phrases else min(1, len(body))


def _rank(clause: Clause, group: Group) -> float:
    placed = clause.placed[group.role]
    subject = clause.group("agent")
    newcomer = subject is not None and subject.members[0].word.pos in ("n",)
    exists = split_id(clause.verb_id)[0] in _THERE and not clause.predicate and newcomer
    return order.rank(group.role, placed.case, clause.voice, placed.subject, root=clause.how.root, exists=exists)


def _called(clause: Clause) -> list[Piece]:
    if not clause.address:
        return []
    return spell(clause.address, Placed(8, bi("किसे पुकारा?", "who is called?"), ("case.8",)))


def _yes_no(style: Style) -> Piece:
    if style == "traditional":
        return Piece(words.unchanging(words.entry("api.ind")), say.API)
    return Piece(words.unchanging(words.entry("kim.ind.2")), say.KIM)


def _adverb(clause: Clause, word: Entry, spots: dict[str, list[Piece]]) -> None:
    if word.pos in ("adj", "num"):
        form = words.noun(words.spec_of(word), "n", 2, 1)
        spots["before_verb"].append(Piece(form, say.adverb(word, form)))
        return
    if word.pos != "ind":
        raise CannotBuild(f"“{word.lemma.deva}” क्रिया-विशेषण नहीं है। इसे वाक्य का भाग बनाकर दीजिए।",
                          f"{word.lemma.iast} is not an adverb. Give it a place of its own in the sentence.")
    if word.lemma.slp1 in ("na", "mA"):
        raise CannotBuild("“नहीं” के लिए नकारात्मक वाक्य चुनिए।", "For “not”, choose a negative sentence.")
    if word.lemma.slp1 == "iti":
        raise CannotBuild("“इति” दो वाक्यों को जोड़ता है। यहाँ एक ही वाक्य बनता है।", "iti joins two sentences. Only one sentence is made here.")
    where = order.spot(word, clause.spec.question)
    if where == "beside_noun":
        raise CannotBuild(f"“{word.lemma.deva}” किसी एक शब्द के साथ आता है। बताइए किसके साथ।",
                          f"{word.lemma.iast} belongs to one word. Say which one.")
    form, line = words.unchanging(word), None
    if where == "after_verb":
        if clause.spec.lakara != "lat" or clause.spec.krt:
            raise CannotBuild("“स्म” केवल वर्तमान काल के साथ आता है।", "sma goes with the present tense only.")
        line = say.SMA
    spots[where].append(Piece(form, say.particle(word, form, line), ind_flags(word)))


# ------------------------------------------------------------------ the end of the sentence: predicate, manner, not, verb

def _ending(clause: Clause, manner: list[Piece]) -> list[Piece]:
    described = _predicate(clause)
    return [*described, *manner, *_verb(clause)]


def _predicate(clause: Clause) -> list[Piece]:
    group = clause.predicate
    if not group:
        return []
    subject, agrees = clause.group("agent"), clause.group("agent").agrees() if clause.group("agent") else Agrees(clause.spec.person, 1, "m")
    about = subject.members[0].word if subject else None
    case = 3 if clause.voice == "impersonal" else 1
    pieces: list[Piece] = []
    for index, one in enumerate(group.members):
        noun = one.word.pos in ("n", "name")
        if not noun:
            one.gender, one.number = agrees.gender, agrees.number
        elif words.is_living(one.word) and one.number == 1 and len(group.members) == 1:
            one.number = agrees.number                        # te CAtrAH; but vedAH pramARam
        spelled = spell(Group("predicate", [one], owners=group.owners if index == 0 else []), Placed(case, bi("क्या, कौन?", "what? who?"), ()))
        main = max(i for i, p in enumerate(spelled) if p.form.features.pos != "ind")
        form = ruled(spelled[main].form, ["agree.pred-noun" if noun else "agree.adj-noun"])
        line = say.predicate(one.word, about, form, case, noun)
        if agrees.disputed and not noun:
            line = say.with_note(line, say.THINGS_MIXED)
        spelled[main] = Piece(form, line, spelled[main].flags)
        pieces += spelled
    if len(group.members) > 1:
        joiner = words.entry(f"{group.joiner}.ind")
        pieces.append(Piece(words.unchanging(joiner), say.JOINED[group.joiner]))
    return pieces


def _verb(clause: Clause) -> list[Piece]:
    return _participle(clause) if clause.spec.krt else _finite(clause)


def _not() -> Piece:
    return Piece(ruled(words.unchanging(words.entry("na.ind")), ["neg.na"]), say.NA)


def _finite(clause: Clause) -> list[Piece]:
    spec, agrees = clause.spec, clause.agrees
    person, number = (agrees.person, agrees.number) if agrees else (3, 1)
    if spec.negative and spec.lakara in ("lot", "lun"):
        return _forbid(clause, person, number)
    form = words.finite(clause.how, spec.lakara, person, number, clause.voice, clause.pada)
    line = say.verb(clause.verb_id, form, agrees, alone=clause.subject is None)
    if clause.predicate and spec.lakara == "lat":
        line = say.with_note(line, say.IS_OPTIONAL)
    verb = Piece(ruled(form, ["agree.verb-subject"]), line, flags_of(form))
    return [_not(), verb] if spec.negative else [verb]


def _forbid(clause: Clause, person: Person, number: Number) -> list[Piece]:
    if clause.voice != "active":
        raise CannotBuild("कर्मवाच्य में मनाही सरल नहीं बनती। “न कर्तव्यम्” जैसा वाक्य लीजिए।",
                          "A ban in the passive is not simple. Take a sentence like na kartavyam, “must not be done”.")
    if clause.spec.lakara == "lot" and person == 1:
        raise CannotBuild("अपने आप को मना करने का वाक्य हम नहीं बनाते।", "We do not make a ban on “I” or “we”.")
    form = words.forbidden(clause.how, person, number, clause.pada)
    line = say.with_note(say.verb(clause.verb_id, form, clause.agrees, alone=clause.subject is None), say.AFTER_MA)
    never = Piece(ruled(words.unchanging(words.entry("mA.ind")), ["neg.ma"]), say.MA)
    return [never, Piece(ruled(form, ["neg.ma"]), line, flags_of(form))]


def _participle(clause: Clause) -> list[Piece]:
    spec, agrees = clause.spec, clause.agrees
    gender, number = (agrees.gender, agrees.number) if agrees else ("n", 1)
    form = words.participle(clause.how, spec.krt, gender, 1, number)
    line = say.verb_form(clause.verb_id, form, agrees, clause.tells_doer)
    if agrees and agrees.disputed:
        line = say.with_note(line, say.THINGS_MIXED)
    pieces = [Piece(ruled(form, ["agree.participle"]), line, flags_of(form))]
    if spec.lakara != "lat":
        person = agrees.person if agrees else 3
        helper = words.finite(words.verb("as.v2")[1], spec.lakara, person, number)
        pieces.append(Piece(helper, say.helper(helper), flags_of(helper)))
    return [_not(), *pieces] if spec.negative else pieces

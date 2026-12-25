"""Noun phrases: a participant with everything that stands beside it, each word in its form."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from .. import library
from ..contracts import Bi, Case, Entry, Form, Gender, Number, Part, RuleRef
from . import order, say, words
from .agreement import Agrees, together
from .errors import CannotBuild
from .roles import Placed

NONE: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Piece:
    """One finished word: its form, why it has it, and what the joining rules must know about it."""
    form: Form
    why: Bi
    flags: frozenset[str] = NONE


@dataclass
class Member:
    word: Entry
    gender: Gender
    number: Number
    beside: list[Entry] = field(default_factory=list)        # adjectives, pronouns, numerals, a second noun
    after: list[Entry] = field(default_factory=list)         # api, eva
    governor: Entry | None = None                            # saha, vinA, prati
    count: Entry | None = None                               # viMSati and above: itself a noun

    @property
    def asks(self) -> bool:
        return self.word.lemma.slp1 == "kim" and not self.after or any(w.lemma.slp1 == "kim" for w in self.beside)

    @property
    def large(self) -> bool:
        """gavAM lakzam: from a hundred thousand on, what is counted stands in the genitive."""
        return self.count is not None and (words.numeral(self.count) or 0) >= 100_000

    def agrees(self) -> Agrees:
        if self.large:
            return Agrees(3, 1, words.gender_of(self.count), False)
        return words.agrees(self.word, self.gender, self.number)


@dataclass
class Group:
    """The words that fill one place, joined by "and" or "or"."""
    role: str
    members: list[Member]
    joiner: str = "ca"
    insisted: Case | None = None
    owners: list[Member] = field(default_factory=list)

    def agrees(self) -> Agrees:
        return together([m.agrees() for m in self.members], self.joiner)

    @property
    def asks(self) -> bool:
        return any(m.asks for m in self.members + self.owners)


# ------------------------------------------------------------------ from the parts of the request

def member(part: Part, wanted_gender: str = "") -> Member:
    word = words.entry(part.entry_id)
    if word.pos in ("v", "ind", "prefix"):
        raise CannotBuild(f"“{word.lemma.deva}” संज्ञा या सर्वनाम नहीं है, इसलिए यहाँ नहीं आ सकता।",
                          f"{word.lemma.iast} is not a noun or a pronoun, so it cannot stand here.")
    found = Member(word, words.gender_of(word, wanted_gender), part.number)
    only = words.spec_of(word).only_number
    if only:
        found.number = only
    for entry_id in part.adjectives:
        _attach(found, words.entry(entry_id))
    return found


def _attach(to: Member, word: Entry) -> None:
    value = words.numeral(word)
    if word.pos == "ind":
        if library.frame_sets(word.id):
            to.governor = word
        elif order.spot(word, False) == "beside_noun":
            to.after.append(word)
        else:
            raise CannotBuild(f"“{word.lemma.deva}” संज्ञा के साथ नहीं, पूरे वाक्य के साथ आता है।",
                              f"{word.lemma.iast} belongs to the whole sentence, not to a noun.")
        return
    if word.pos in ("v", "prefix"):
        raise CannotBuild(f"“{word.lemma.deva}” विशेषण नहीं है।", f"{word.lemma.iast} is not an adjective.")
    if value is not None and words.counts_as_noun(value):
        to.count, to.number = word, 3
        return
    if value is not None:
        to.number = 1 if value == 1 else 2 if value == 2 else 3
    to.beside.append(word)


# ------------------------------------------------------------------ to words

def spell(group: Group, placed: Placed, called: str = "") -> list[Piece]:
    """`called` names the place in the explanation when that is not the role itself."""
    pieces: list[Piece] = []
    for index, one in enumerate(group.members):
        pieces += _member(one, called or group.role, placed, group.owners if index == 0 else [])
    if len(group.members) > 1:
        joiner = words.entry(f"{group.joiner}.ind")
        pieces.append(Piece(words.unchanging(joiner), say.JOINED[group.joiner]))
    return pieces


def _member(one: Member, role: str, placed: Placed, owners: list[Member]) -> list[Piece]:
    if one.governor:
        placed = _governed(one.governor, placed)
    main = _main(one, role, placed)
    around = [(order.beside(w), _beside(w, one, placed.case)) for w in one.beside]
    around += [(order.OWNER, p) for o in owners for p in _owner(o, one.word)]
    if one.count and not one.large:
        around.append((3.0, _count(one, placed)))
    pieces = [piece for _, piece in sorted(around, key=lambda a: a[0])]
    pieces.append(main)
    if one.large:
        pieces.append(_count(one, placed))                    # gavAM lakzam
    pieces += [Piece(words.unchanging(w), say.particle(w, words.unchanging(w))) for w in one.after]
    if one.governor:
        helper = Piece(words.unchanging(one.governor), say.particle(one.governor, words.unchanging(one.governor)), ind_flags(one.governor))
        before = library.frame_sets(one.governor.id)[0].position == "before"
        pieces = [helper, *pieces] if before else [*pieces, helper]
    return pieces


def _governed(by: Entry, placed: Placed) -> Placed:
    frame = library.frame_sets(by.id)[0].frames[0]
    return Placed(frame.cases[0], frame.question, placed.rules, None)


def _main(one: Member, role: str, placed: Placed) -> Piece:
    spec = words.spec_of(one.word)
    if one.large:
        form = ruled(words.noun(spec, one.gender, 6, 3), ["case.6"])
        return Piece(form, say.counted_of(one.word, one.count, form), flags_of(form))
    form = ruled(words.noun(spec, one.gender, placed.case, one.number), placed.rules)
    line = say.governed(one.word, one.governor, placed, form) if one.governor else say.participant(one.word, role, placed, form)
    return Piece(form, line, flags_of(form) | ({"vocative"} if placed.case == 8 else NONE))


def _beside(word: Entry, one: Member, case: Case) -> Piece:
    spec = words.spec_of(word)
    if word.pos in ("n", "name"):
        form = ruled(words.noun(spec, words.gender_of(word), case, one.number), ["agree.pred-noun"])
        return Piece(form, say.beside_noun(word, one.word, form), flags_of(form))
    form = ruled(words.noun(spec, one.gender, case, one.number), ["agree.numeral" if word.pos == "num" else "agree.adj-noun"])
    return Piece(form, say.adjective(word, one.word, form), flags_of(form))


def _owner(one: Member, of: Entry) -> list[Piece]:
    form = ruled(words.noun(words.spec_of(one.word), one.gender, 6, one.number), ["case.6"])
    return [*(_beside(w, one, 6) for w in sorted(one.beside, key=order.beside)), Piece(form, say.owner(one.word, of, form), flags_of(form))]


def _count(one: Member, placed: Placed) -> Piece:
    form = ruled(words.noun(words.spec_of(one.count), words.gender_of(one.count), placed.case, 1), ["agree.numeral"])
    return Piece(form, say.counted(one.count, one.word, form), flags_of(form))


def ruled(form: Form, rules: Iterable[str]) -> Form:
    """The form with the rule cards that explain it put first."""
    known = [RuleRef(id=r) for r in rules if library.rule(r)]
    return form.model_copy(update={"rules": known + [r for r in form.rules if r not in known]})


def flags_of(form: Form) -> frozenset[str]:
    """A dual in I, U, e and amI never merge with the next word (1.1.11-12)."""
    if form.features.number == 2 and form.text.slp1[-1] in "IUe" or form.text.slp1 == "amI":
        return frozenset({"dual"})
    return NONE


def ind_flags(word: Entry) -> frozenset[str]:
    return frozenset({"r_final"}) if word.lemma.slp1.endswith("r") else NONE

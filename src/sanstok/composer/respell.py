"""Putting a word of the sentence into another form, and the verb with its little words into another tense, person or voice."""

from __future__ import annotations

from dataclasses import dataclass, replace

from .. import forms
from ..contracts import Bi, Case, Form, Gender, Lakara, Number, Person, VerbSpec, Voice
from . import say, words
from .draft import Draft
from .parse import Parsed, Phrase, Seen, entry_of
from .wording import CASES, NUMBERS, TENSES, WHO, bi


_GIVES = frozenset({"yam"})                                  # yacCati "gives" has dattavAn and dAsyati beside it, not yatavAn


class NoChange(Exception):
    """This change cannot be made for this sentence, so it is not offered."""


def again(seen: Seen, *, gender: Gender | None = None, case: Case | None = None, number: Number | None = None) -> Form:
    """The same word in another case, number or gender."""
    f = seen.f
    old = f.gender or "m", f.case, f.number
    new = gender or old[0], case or old[1], number or old[2]
    if seen.krt:
        spec = forms.participle(seen.analysis.verb, seen.krt) if seen.analysis.verb else None
    else:
        entry = entry_of(seen)
        spec = words.spec_of(entry) if entry and entry.nominal else None
    if spec is None or seen.text not in {form.text.slp1 for form in forms.decline_cell(spec, *old)} and f.pos != "pron":
        raise NoChange                                        # we would not write the word as it stands, so we do not know it
    return words.participle(seen.analysis.verb, seen.krt, *new) if seen.krt else words.noun(spec, *new)


def phrase(draft: Draft, one: Phrase, why: Bi, *, gender: Gender | None = None, case: Case | None = None, number: Number | None = None) -> None:
    """A noun and all that agrees with it."""
    new = {"gender": gender, "case": case, "number": number}
    draft.put(one.head, again(one.head, **new), why)
    for s in one.beside:
        form = again(s, **new)
        f = form.features
        draft.put(s, form, bi(f"साथ वाले शब्द “{_shown(one.head).hi}” जैसा रूप: {CASES[f.case].hi}, {NUMBERS[f.number].hi}।",
                              f"It matches its noun {_shown(one.head).en}: {CASES[f.case].en}, {NUMBERS[f.number].en}."))


def _shown(seen: Seen) -> Bi:
    lemma = seen.analysis.lemma
    return bi(lemma.deva, lemma.iast)


# ------------------------------------------------------------------ the verb

@dataclass(frozen=True)
class State:
    """What the verb of a sentence says besides its meaning."""
    lakara: Lakara | None                                    # None for a participle
    krt: str
    person: Person
    number: Number
    gender: Gender
    voice: Voice
    negative: bool

    def but(self, **changes) -> State:
        return replace(self, **changes)


def state(p: Parsed) -> State:
    """The state of the verb as it is. A sentence without a verb counts as "is"."""
    agrees, shown = p.agrees(), p.shown_gender()
    negative = p.little("na", "mA") is not None
    if p.verb is None:
        if agrees is None or not p.predicate or p.unknown:
            raise NoChange                                    # not a sentence yet, or the word we do not know is its verb
        return State("lat", "", agrees.person, agrees.number, shown or agrees.gender, "active", negative)
    f = p.verb.f
    if f.lakara:
        gender = shown or (agrees.gender if agrees else "m")
        return State(f.lakara, "", f.person, f.number, gender, f.voice or "active", negative)
    person = agrees.person if agrees else p.helper.f.person if p.helper else 3
    voice: Voice = "active" if p.tells_doer else "passive" if p.subject else "impersonal"
    return State(None, p.verb.krt, person, f.number, f.gender or "m", voice, negative)


def verb_spec(p: Parsed) -> VerbSpec:
    if p.verb is None:
        return words.verb("as.v2")[1]
    spec = p.verb.analysis.verb
    if spec is None:
        raise NoChange
    return spec


def tense_line(lakara: Lakara) -> Bi:
    return bi(f"क्रिया अब इस रूप में: {TENSES[lakara].hi}।", f"The verb is now in {TENSES[lakara].en}.")


def agree_line(s: State) -> Bi:
    who = WHO[s.person, s.number]
    return bi(f"क्रिया करने वाले के साथ बदलती है: {who.hi}।", f"The verb follows its subject: {who.en}.")


def set_verb(draft: Draft, p: Parsed, new: State, why: Bi, spec: VerbSpec | None = None) -> None:
    """Rewrite the verb, "not" and the helper verb for the new state."""
    old, spec = state(p), spec or verb_spec(p)
    _known(p)
    same_pada = p.verb.f.pada if p.verb and p.verb.finite and new.voice == old.voice == "active" and spec == p.verb.analysis.verb else None
    forbids = new.negative and new.lakara == "lot" or new.lakara == "lun" and new.negative
    if forbids and (new.voice != "active" or new.person == 1) or (forbids or old.negative != new.negative) and p.not_the_verb():
        raise NoChange
    if p.verb and p.verb.f.lakara == "lun" and not forbids and not getattr(entry_of(p.verb), "level", None):
        raise NoChange                                        # mA SucaH is "do not grieve", but by its form it belongs to Sucyati "decays"
    if p.verb and p.verb.analysis.verb.root in _GIVES and (new.krt or new.lakara == "lrt" or new.voice != "active"):
        raise NoChange
    if new.krt:
        form = words.participle(spec, new.krt, new.gender, 1, new.number)
    elif forbids:
        form = words.forbidden(spec, new.person, new.number, same_pada)
        why = say.with_note(why, say.AFTER_MA)
    else:
        form = words.finite(spec, new.lakara, new.person, new.number, new.voice, same_pada)
    if p.verb is None:
        if new.lakara != "lat":
            draft.add(form, why, lemma="as")
    else:
        draft.put(p.verb, form, why)
    _helper(draft, p, new)
    _negation(draft, p, new, forbids)


def _known(p: Parsed) -> None:
    """Refuse a verb that our tables would not write the way it stands."""
    if p.verb is None or not p.verb.finite or p.verb.f.lakara == "lun":
        return
    f = p.verb.f
    voice = "active" if f.voice in (None, "active") else "passive"
    if p.verb.text not in {form.text.slp1 for form in forms.conjugate_cell(verb_spec(p), f.lakara, f.person, f.number, voice, None)}:
        raise NoChange


def _helper(draft: Draft, p: Parsed, new: State) -> None:
    if p.helper is None:
        return
    if new.krt:
        f = p.helper.f
        draft.put(p.helper, words.finite(p.helper.analysis.verb, f.lakara, new.person, new.number), agree_line(new))
    else:
        draft.drop(p.helper, bi("क्रिया का नया रूप अकेला ही काल बता देता है।", "The new form of the verb shows the time by itself."))


def _negation(draft: Draft, p: Parsed, new: State, forbids: bool) -> None:
    there, word = p.little("na", "mA"), "mA.ind" if forbids else "na.ind"
    if not new.negative:
        if there:
            draft.drop(there, bi("“नहीं” हटा दिया।", "“Not” is taken out."))
        return
    form, line = words.unchanging(words.entry(word)), say.MA if forbids else say.NA
    if there:
        draft.put(there, form, line)
    else:
        said = [s for q in p.predicate for s in [*q.words(), *q.owners]]
        first = p.verb or min(said, key=lambda s: s.index, default=None)   # saH na mama mitram
        if first is None:
            raise NoChange
        draft.add(form, line, before=first)


def pronoun(person: Person, gender: Gender, case: Case, number: Number) -> Form:
    entry = words.entry({1: "asmad.pron", 2: "yuzmad.pron", 3: "tad.pron"}[person])
    return words.noun(words.spec_of(entry), gender, case, number)



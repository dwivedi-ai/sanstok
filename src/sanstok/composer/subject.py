"""Changes that begin at the subject: one, two, many; I, you, he; feminine; more respectful."""

from __future__ import annotations

from .. import dictionary, forms
from ..contracts import Entry, Form, Gender, Number, Person
from . import say, words
from .draft import Draft
from .parse import Parsed, Phrase, Seen, entry_of, living
from .respell import NoChange, State, again, agree_line, phrase, pronoun, set_verb, state
from .verbal import Make, front
from .wording import GENDERS, HOW_MANY, NUMBERS, WHO, bi

_POINTING = frozenset({"tad", "etad", "idam", "adas"})
_COUNTING = frozenset({"sarva", "viSva", "bahu", "uBa", "uBaya", "eka", "kati", "aneka", "katipaya", "ekAkin"})


def _one_subject(p: Parsed) -> Phrase | None:
    """The subject, if it is a single noun or left out."""
    if len(p.subject) > 1 or p.unknown or p.passive and not p.subject:
        raise NoChange
    return p.subject[0] if p.subject else None


def _points_at(p: Parsed, noun: Seen) -> bool:
    """sA nadI asti, etat pustakam: the pronoun stands for the thing named, so both are one or many together."""
    if len(p.subject) != 1 or p.subject[0].beside or p.subject[0].head.lemma not in _POINTING:
        return False
    one = p.subject[0].head.f
    return (one.gender, one.number) == (noun.f.gender, noun.f.number)


def _predicate(draft: Draft, p: Parsed, *, gender: Gender | None = None, number: Number | None = None) -> None:
    for one in p.predicate:
        noun = one.head.f.pos in ("n", "name")
        if noun and (gender or living(one.head) is not True and not _points_at(p, one.head)):
            raise NoChange                                    # vedAH pramARam: such a noun need not follow its subject
        phrase(draft, one, bi("यह शब्द करने वाले के बारे में है, इसलिए उसी के साथ बदलता है।", "This word describes the subject, so it changes with it."),
               gender=gender, number=number)


# ------------------------------------------------------------------ how many

def number(count: Number) -> Make:
    def make(draft: Draft, p: Parsed) -> None:
        now, one = state(p), _one_subject(p)
        if now.number == count or now.voice == "impersonal":
            raise NoChange
        if one:
            entry = entry_of(one.head)
            if one.head.f.pos == "name" or entry is None or words.spec_of(entry).only_number:
                raise NoChange
            if any(s.f.pos == "num" or s.lemma in _COUNTING for s in one.beside) or one.head.lemma in _COUNTING or one.head.id in ("kim.pron", "kaScit.pron"):
                raise NoChange
            if any(s.lemma == "kati" and s.index == one.head.index - 1 for s in p.words):
                raise NoChange                                # kati bAlakAH: "how many" is always plural
            phrase(draft, one, bi(f"{HOW_MANY[count].hi} हों तो {NUMBERS[count].hi}।", f"For {HOW_MANY[count].en}, the {NUMBERS[count].en}."), number=count)
        elif p.verb is None or p.verb.krt:
            raise NoChange
        _predicate(draft, p, number=count)
        new = now.but(number=count)
        set_verb(draft, p, new, agree_line(new))
    return make


# ------------------------------------------------------------------ who

def person(who: Person) -> Make:
    def make(draft: Draft, p: Parsed) -> None:
        now, one = state(p), _one_subject(p)
        polite = one is not None and one.head.lemma == "Bavat"
        if now.person == who and not (who == 2 and polite) or now.voice != "active" or polite and who == 3:
            raise NoChange
        if any(s.lemma == {1: "asmad", 2: "yuzmad"}.get(who, "-") or s.case == 8 for s in p.words):
            raise NoChange
        if who == 1 and (now.lakara in ("lot", "lit") or now.lakara == "lun" and now.negative):
            raise NoChange
        if one:
            _swap(draft, p, one, who, now)
        elif p.verb is None or p.verb.krt:
            raise NoChange
        for q in p.predicate:
            if q.head.f.pos in ("n", "name") and living(q.head) is not True:
                raise NoChange
        new = now.but(person=who)
        set_verb(draft, p, new, agree_line(new))
    return make


def _swap(draft: Draft, p: Parsed, one: Phrase, who: Person, now: State) -> None:
    """The subject becomes a pronoun."""
    if one.owners or any(s.lemma not in _POINTING for s in one.beside) or one.head.id == "kim.pron" or living(one.head) is False:
        raise NoChange
    if one.head.f.pos == "n" and living(one.head) is None:
        raise NoChange                                        # tArakAH prakASante: not "we shine"
    if any(s.lemma in ("api", "eva", "cit", "cana") and s.index == one.head.index + 1 for s in p.words):
        raise NoChange
    for s in one.beside:
        draft.drop(s, bi("अब इसकी ज़रूरत नहीं।", "It is not needed any more."))
    name = WHO[who, now.number]
    draft.put(one.head, pronoun(who, now.gender, 1, now.number), bi(f"करने वाला अब: {name.hi}।", f"The subject is now: {name.en}."), lemma="pronoun")


# ------------------------------------------------------------------ gender

def feminine_of(entry: Entry) -> Entry | None:
    """bAlaka -> bAlikA, if the dictionary knows that word."""
    if entry.pos != "n" or entry.nominal is None or "m" not in entry.nominal.genders or words.is_living(entry) is not True:
        return None
    for spec in forms.feminine(entry.nominal):
        for found in dictionary.by_lemma(spec.stem, "n"):
            if found.nominal and found.nominal.genders == ["f"] and words.is_living(found) and found.level:
                return found
    return None


_UNLIKE = {"rAjYI": "rAjan", "patnI": "pati", "yuvati": "yuvan", "SvaSrU": "SvaSura", "saKI": "saKi"}


def masculine_of(entry: Entry) -> Entry | None:
    lemma = entry.lemma.slp1
    if entry.pos != "n" or entry.nominal is None or entry.nominal.genders != ["f"]:
        return None
    guesses = [_UNLIKE.get(lemma, lemma[:-1] + "a"), *([lemma[:-3] + "aka"] if lemma.endswith("ikA") else [])]
    for guess in guesses:
        for found in dictionary.by_lemma(guess, "n"):
            partner = feminine_of(found)
            if partner and partner.id == entry.id:
                return found
    return None


def gender(target: Gender) -> Make:
    def make(draft: Draft, p: Parsed) -> None:
        now, one = state(p), _one_subject(p)
        if one is None or now.gender == target or now.gender == "n" or now.voice == "impersonal":
            raise NoChange
        why = bi(f"अब {GENDERS[target].hi}।", f"Now {GENDERS[target].en}.")
        head = one.head
        if head.lemma in ("asmad", "yuzmad"):
            if not (p.predicate or p.verb and p.verb.krt):
                raise NoChange                                # the sentence does not show the gender of "I"
        elif head.f.pos == "pron":
            if head.id == "kim.pron":
                raise NoChange
            phrase(draft, one, why, gender=target)
        else:
            _partner(draft, p, one, target)
        _predicate_gender(draft, p, target)
        new = now.but(gender=target)
        if p.verb and p.verb.krt:
            set_verb(draft, p, new, agree_line(new))
    return make


def _partner(draft: Draft, p: Parsed, one: Phrase, target: Gender) -> None:
    entry = entry_of(one.head)
    other = entry and (feminine_of(entry) if target == "f" else masculine_of(entry))
    if not other or any(s.f.pos in ("n", "name") for s in one.beside):
        raise NoChange
    if any(s.id == other.id for s in p.words):
        raise NoChange                                        # patnI patiM pfcCati: not "the husband asks the husband"
    f, name = one.head.f, words.gloss(other.id)
    form = words.noun(words.spec_of(other), target, f.case, f.number)
    draft.put(one.head, form, bi(f"“{name.hi}” के लिए अलग शब्द है: {other.lemma.deva}।", f"“{name.en}” has its own word: {other.lemma.iast}."), lemma=other.lemma.slp1)
    for s in one.beside:
        draft.put(s, again(s, gender=target), bi("साथ वाला शब्द भी वही लिंग लेता है।", "The word beside it takes the same gender."))


def _predicate_gender(draft: Draft, p: Parsed, target: Gender) -> None:
    for q in p.predicate:
        if q.head.f.pos not in ("n", "name"):
            phrase(draft, q, bi("यह शब्द करने वाले के बारे में है, इसलिए वही लिंग लेता है।", "This word describes the subject, so it takes the same gender."), gender=target)
            continue
        entry = entry_of(q.head)
        if entry is None or living(q.head) is not True:
            raise NoChange                                    # ezaH vfkzaH: "this" goes with the tree, not with a person
        _partner(draft, p, q, target)


# ------------------------------------------------------------------ respect

def respectful(draft: Draft, p: Parsed) -> None:
    """tvam gacCasi -> BavAn gacCati."""
    yours = [s for s in p.words if s.lemma == "yuzmad"]
    now = state(p)
    second = now.person == 2 and now.voice == "active"
    if p.unknown or len(p.subject) > 1 or not yours and not second or second and p.verb is None and not yours:
        raise NoChange
    shown: Gender = now.gender if second and (p.predicate or now.krt) else "m"
    polite = words.entry("Bavat.pron")
    why = bi("आदर के लिए “तुम” की जगह “भवत्” (आप)।", "For respect, bhavat stands in place of “you”.")
    if shown == "m":
        why = say.with_note(why, bi("स्त्री से बात हो तो: भवती।", "To a woman: bhavatī."))
    for s in yours:
        draft.put(s, _polite(polite, shown, s), why, lemma="Bavat")
    if second and not any(s.case == 1 for s in yours):
        draft.add(words.noun(words.spec_of(polite), shown, 1, now.number), why, before=_place(p), lemma="Bavat")
    if now.person == 2:
        set_verb(draft, p, now.but(person=3), bi("“भवत्” के साथ क्रिया “वह” वाले रूप में आती है।", "With bhavat the verb takes the form for “he” or “she”."))


def _polite(entry: Entry, shown: Gender, s: Seen) -> Form:
    return words.noun(words.spec_of(entry), shown, s.case, s.f.number)


def _place(p: Parsed) -> Seen:
    """After a question word, else first."""
    first = front(p)
    if first.f and first.f.pos == "ind" and first.lemma in ("kim", "api"):
        return next((s for s in p.words if s.index > first.index), first)
    return first

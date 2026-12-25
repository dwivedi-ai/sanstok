"""Fresh exercises for one skill, without end.

A skill is turned into a small plan: which sentence to make and what to ask about it. Recognising comes first, then
making the form, then whole sentences, because only what a learner produces do they learn to produce (Shintani, Li and
Ellis 2013). Skills that no plan covers, such as verse or style, give exercises of the lessons that practise them.
"""

from __future__ import annotations

import random
from collections import OrderedDict
from collections.abc import Callable, Iterable
from dataclasses import replace
from functools import lru_cache, partial

from .. import library, sandhi
from ..contracts import Bi, Exercise
from . import linked, saying, words
from . import questions as ask
from .loading import exercise as lesson_exercise
from .loading import lessons, skill_titles, syllabus
from .material import levels, material
from .messages import sanskrit
from .scenes import Maker, Scene, Who, declined, finite, with_adjective, with_owner

Plan = Callable[[Maker, int], Exercise | None]     # int: how far along the set is, 0 at the start
_TRIES = 12
_KEPT = 4000
_made: OrderedDict[str, Exercise] = OrderedDict()   # so that an answer can be marked by the id of its exercise


def drill(skill: str, n: int = 10, level: int = 1, known: Iterable[str] = (), seed: int | str | None = None, first: int = 0) -> list[Exercise]:
    """`n` new exercises for a skill. `level` 1 to 5 is the stage of the learner; `known` the words they have met;
    `first` how often the skill has come up before, so that a single card moves on from choosing to writing."""
    maker = Maker(random.Random(seed), max(1, min(5, level)), frozenset(known))
    plan = _plan(skill)
    out: list[Exercise] = []
    seen: set[tuple[str, str]] = set()
    if plan:
        for i in range(first, first + n):
            for attempt in range(_TRIES):
                x = plan(maker, i + attempt // 4)      # a word without a Hindi gloss can still be inflected
                key = (x.prompt.hi, x.show.slp1 if x.show else "") if x else ("", "")
                if x and x.answers and key not in seen:
                    seen.add(key)
                    out.append(x.model_copy(update={"skills": list(dict.fromkeys([skill, *x.skills]))}))
                    break
    if len(out) < n:
        out += _from_lessons(skill, n - len(out), maker)
    return [keep(x) for x in out]


def keep(exercise: Exercise) -> Exercise:
    """Remember a made exercise, so that its answer can be marked by its id."""
    if exercise.id.startswith("drill:"):
        _made[exercise.id] = exercise
        while len(_made) > _KEPT:
            _made.popitem(last=False)
    return exercise


def find(exercise_id: str) -> Exercise | None:
    """A lesson exercise, or one made by `drill` since the program started."""
    return _made.get(exercise_id) or lesson_exercise(exercise_id)


def covered(skill: str) -> bool:
    """Whether fresh exercises can be made; otherwise `drill` repeats those of the lessons."""
    return _plan(skill) is not None


def topics() -> list[str]:
    """The skills `drill` has something for. Writing a story, say, is practised by writing, not by exercises."""
    asked = {skill for x in _with_an_answer() for skill in x.skills}
    return [skill for skill in skill_titles() if skill in asked or covered(skill)]


def _with_an_answer() -> list[Exercise]:
    return [s.exercise for x in lessons() for s in x.steps if s.exercise and s.exercise.kind != "free_write"]


def _from_lessons(skill: str, n: int, maker: Maker) -> list[Exercise]:
    found = [x for x in _with_an_answer() if skill in x.skills]
    return maker.rng.sample(found, min(n, len(found)))


# ------------------------------------------------------------------ which plan

def _plan(skill: str) -> Plan | None:
    head, _, rest = skill.partition(".")
    if skill.startswith("word:"):
        return _word(skill[5:])
    if skill in _SINGLE:
        return _SINGLE[skill]
    parts = rest.split(".")
    if head == "case" and len(parts) == 2 and parts[1] in _NUMBER:
        return _case(int(parts[0]), _NUMBER[parts[1]])
    if head == "tense" and len(parts) == 3 and parts[0] == "lat":
        return _person(int(parts[1]), _NUMBER[parts[2]])
    if head == "tense" and parts[0] in _OLD_TENSES:
        return _old_tense(parts[0])
    if head == "tense" and parts[0] in ask.ORDINARY:
        return _tense(parts[0])
    if head == "stem" and rest in _STEMS:
        return _stem(rest)
    if head == "pron" and rest in _PRONOUNS:
        return _pronoun(_PRONOUNS[rest])
    if head == "verb" and (rest.startswith("gana") or rest in ("atmanepada", "kf")):
        return _verb_class(rest)
    return None


_NUMBER = {"s": 1, "d": 2, "p": 3}
_OLD_TENSES = ("lit", "lun", "lut", "lrn", "ashirlin")


def _cycle(i: int, *plans: Callable[[], Exercise | None]) -> Exercise | None:
    return plans[i % len(plans)]()


# ------------------------------------------------------------------ cases

_ROLES = {2: ("object", "place"), 3: ("companion", "instrument"), 4: ("recipient",), 5: ("source",), 7: ("place",)}


def _case(case: int, number: int) -> Plan:
    def scene(m: Maker) -> tuple[Scene, str] | None:
        if case == 1:
            made = m.scene(m.verb(lambda v: "young" in v.subjects or "person" in v.subjects), number=number)
            return (made, "subject") if made and made.subject.number == number else None
        if case == 6:
            verb = m.verb(lambda v: v.id in ("paW.v1", "dfS.v1", "A-nI.v1", "Sru.v1", "grah.v9"))
            made = m.scene(verb, nouns={"object": lambda n: bool(n.groups & {"reading", "gift", "tale", "tool"})})
            owner = m.noun(frozenset({"person"}), lambda n: "parent" not in n.groups or number == 1, [made.subject] if made else [])
            return (with_owner(made, "object", Who(owner, number=number)), "object") if made and owner else None
        verb = m.verb(lambda v: any(p.role in _ROLES[case] and p.cases[0] == case for p in v.places) and (not v.many or number == 3))
        role = next(p.role for p in verb.places if p.role in _ROLES[case] and p.cases[0] == case)
        made = m.scene(verb, roles=[role], numbers={role: number})
        return (made, role) if made and made.who(role)[0].number == number else None

    def plan(m: Maker, i: int) -> Exercise | None:
        skills = [f"case.{case}.{'sdp'[number - 1]}"]
        if case == 8:
            return _calling(m, number, skills)
        noun = partial(_form_in, m, case, number, skills)
        found = scene(m)
        if found is None:
            return noun()
        s, role = found
        if case == 6:
            return _cycle(i, lambda: _owner_gap(m, s, skills), noun, lambda: ask.translate(m, s, skills))

        def wrong() -> Exercise | None:
            return _trap(m, _CASE_TRAPS.get(case, ()), skills, number) or ask.gap(m, s, role, skills)

        return _cycle(i, lambda: ask.job(m, s, role, skills), lambda: ask.pick(m, s, role, skills), lambda: ask.gap(m, s, role, skills), noun,
                      lambda: ask.translate(m, s, skills), wrong, lambda: ask.gap(m, s, role, skills))
    return plan


def _owner_gap(m: Maker, s: Scene, skills: list[str]) -> Exercise:
    owner = s.who("object")[0].owner
    before, after = s.around("object", "first")
    return ask.made(m, "fill", ask.with_word(ask.meaning(s), owner.id), owner.forms([6]), [*skills, f"word:{owner.id}"],
                    show=f"{before} ___ {after}.")


def _calling(m: Maker, number: int, skills: list[str]) -> Exercise | None:
    n = m.noun(frozenset({"person", "divine"}), lambda n: n.number(number) == number)
    return ask.noun_form(m, n.id, 8, number, skills) if n else None


def _form_in(m: Maker, case: int, number: int, skills: list[str], where: Callable = lambda n: True) -> Exercise | None:
    n = m.pick([n for n in material().nouns.values() if m.allowed(n.id) and n.number(number) == number and where(n)], lambda n: n.id)
    return ask.noun_form(m, n.id, case, number, skills) if n else None


# ------------------------------------------------------------------ persons and tenses

def _doer(m: Maker, person: int, number: int) -> Who | None:
    return Who(person=person, number=number, gender=m.rng.choice("mf") if person == 3 else "")


def _with_people(v) -> bool:
    return bool(v.subjects & {"person", "young", "reader", "eater"}) and not v.liked


def _person(person: int, number: int) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        skills = [f"tense.lat.{person}.{'sdp'[number - 1]}", "agree.verb"]
        verb = m.verb(_with_people)
        doer = _doer(m, person, number) if person != 3 or i % 2 else None
        s = m.scene(verb, subject=doer, number=number)
        if s is None or s.subject.number != number:
            return None

        def turned() -> Exercise | None:
            return ask.turn_number(m, replace(s, subject=replace(s.subject, number=1 if number > 1 else 3)), number, skills)

        return _cycle(i, lambda: ask.pick(m, s, "verb", skills), lambda: ask.gap(m, s, "verb", skills),
                      lambda: ask.verb_form(m, verb.id, "lat", person, number, skills),
                      turned, lambda: ask.translate(m, s, skills), lambda: _agreement_trap(m, s, skills))
    return plan


def _tense(lakara: str) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        skills = [f"tense.{lakara}"]
        verb = m.verb(lambda v: _with_people(v) and (v.wish or lakara in ("lan", "lrt")) and not v.only)
        person = m.rng.choice((3, 3, 3, 1, 2)) if lakara != "lot" else m.rng.choice((3, 2))
        number = m.rng.choice((1, 1, 1, 3, 2) if m.level < 3 else (1, 3, 2))
        polite = lakara == "lot" and person == 3 and i % 2
        doer = Who(gender=m.rng.choice("mf"), polite=True) if polite else _doer(m, person, number) if person != 3 else None
        s = m.scene(verb, lakara=lakara, subject=doer, number=number)
        if s is None:
            return None
        now = replace(s, lakara="lat")
        return _cycle(i, lambda: ask.pick(m, s, "verb", skills), lambda: ask.gap(m, s, "verb", skills),
                      lambda: ask.turn_tense(m, now, lakara, skills),
                      lambda: ask.verb_form(m, verb.id, lakara, s.subject.person, s.subject.number, skills), lambda: ask.translate(m, s, skills),
                      lambda: _trap(m, ("ne",), skills) if lakara == "lan" else ask.turn_tense(m, now, lakara, skills))
    return plan


def _old_tense(lakara: str) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        verb = m.verb(lambda v: not v.only)
        person, number = m.rng.choice(((3, 1), (3, 1), (3, 3), (1, 1), (3, 2)))
        return ask.verb_form(m, verb.id, lakara, person, number, [f"tense.{lakara}"])
    return plan


def _verb_class(name: str) -> Plan:
    def fits(v) -> bool:
        e = words.entry(v.id)
        if name == "atmanepada":
            return e.verb.padas == ["A"]
        if name == "kf":
            return v.id == "kf.v8"
        if v.id == "Sru.v1":                       # SfRoti is listed with bhU, but goes like class 5
            return name == "gana5"
        return v.id.endswith(f".v{name[4:]}")

    def plan(m: Maker, i: int) -> Exercise | None:
        skills = [f"verb.{name}"]
        pool = [v for v in material().verbs.values() if fits(v)]
        verb = m.pick(pool, lambda v: v.id)
        lakara = m.rng.choice(("lat", "lat", "lan", "lrt") if m.level < 3 else ask.ORDINARY)
        person, number = m.rng.choice((3, 3, 1, 2)), m.rng.choice((1, 1, 3, 2))
        s = m.scene(verb, lakara=lakara, number=number, subject=_doer(m, person, number) if person != 3 and _with_people(verb) else None)
        if s is None:
            return None
        return _cycle(i, lambda: ask.pick(m, s, "verb", skills), lambda: ask.gap(m, s, "verb", skills),
                      lambda: ask.verb_form(m, verb.id, lakara, person, number, skills),
                      lambda: ask.translate(m, s, skills), lambda: ask.turn_tense(m, replace(s, lakara="lat"), "lan", skills))
    return plan


# ------------------------------------------------------------------ word classes

_STEMS: dict[str, tuple[str, str]] = {"a-m": ("a", "m"), "a-n": ("a", "n"), "aa-f": ("A", "f"), "ii-f": ("I", "f"), "i-m": ("i", "m"),
                                      "i-f": ("i", "f"), "u-m": ("u", "m"),
                                      "u-f": ("u", "f"), "u-n": ("u", "n"), "f": ("f", ""), "an": ("an", ""), "in": ("in", ""), "vat": ("at", ""),
                                      "vas": ("vas", ""),
                                      "as": ("as", ""), "is-us": ("is us", ""), "consonant": ("c j t d S k p", ""),
                                      "irregular": ("saKi.n pati.n strI.n go.n paTin.n pums.n", "")}


@lru_cache(maxsize=64)
def _course_words(stem: str) -> tuple[str, ...]:
    ends, gender = _STEMS[stem]
    if "." in ends:
        return tuple(w for w in ends.split() if words.entry(w))
    out = []
    for plan in syllabus().values():
        for w in plan["words"]:
            e = words.entry(w)
            if e and e.nominal and e.pos in ("n", "adj") and any(e.nominal.stem.endswith(x) for x in ends.split()) and (not gender or e.nominal.genders == [gender]):
                if stem in ("consonant",) and e.nominal.stem.endswith(("vat", "mat", "at")):
                    continue
                out.append(w)
    return tuple(dict.fromkeys(out))


def _stem(stem: str) -> Plan | None:
    def plan(m: Maker, i: int) -> Exercise | None:
        skills = [f"stem.{stem}"]
        pool = [w for w in _course_words(stem) if m.allowed(w)] or list(_course_words(stem))
        chosen = m.pick(pool, lambda w: w)
        e = words.entry(chosen)
        case, number = m.rng.choice(_CELLS[min(m.level, 3)])
        if i % 2 and (s := _scene_with(m, chosen)):
            made, role = s
            return _cycle(i // 2, lambda: ask.pick(m, made, role, skills), lambda: ask.gap(m, made, role, skills),
                          lambda: ask.translate(m, made, skills))
        gender = m.rng.choice(e.nominal.genders) if e.pos == "adj" else ""
        return ask.noun_form(m, chosen, case, number, skills, gender)
    return plan if _course_words(stem) else None


_CELLS = {1: ((1, 1), (1, 3), (2, 1), (2, 1), (2, 3), (3, 1), (6, 1), (7, 1)),
          2: ((1, 1), (1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 3), (4, 1), (5, 1), (6, 1), (6, 3), (7, 1), (7, 3)),
          3: tuple((c, n) for c in range(1, 8) for n in (1, 2, 3))}


def _scene_with(m: Maker, entry_id: str) -> tuple[Scene, str] | None:
    """A sentence in which this noun has a place."""
    noun = material().nouns.get(entry_id)
    if noun is None:
        return None
    seats = [(v, "subject") for v in material().verbs.values() if v.subjects & noun.groups]
    seats += [(v, p.role) for v in material().verbs.values() for p in v.places if p.groups & noun.groups] * 2
    seats = [x for x in seats if m.allowed(x[0].id)] or seats
    if not seats:
        return None
    verb, role = m.rng.choice(seats)
    number = noun.number(m.rng.choice((1, 1, 3, 2)))
    if verb.many and role == "object":
        number = 3
    subject = Who(noun, number=number) if role == "subject" else None
    s = m.scene(verb, subject=subject, roles=[role], nouns={role: lambda n: n.id == entry_id}, numbers={role: number})
    return (s, role) if s else None


# ------------------------------------------------------------------ pronouns

_PRONOUNS = {"asmad": ("asmad.pron",), "yuzmad": ("yuzmad.pron",), "tad": ("tad.pron", "etad.pron"), "kim": ("kim.pron",), "yad": ("yad.pron",),
             "idam": ("idam.pron", "adas.pron"),
             "sarva": ("sarva.pron", "anya.pron")}


def _pronoun(ids: tuple[str, ...]) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        chosen = m.rng.choice(ids)
        skills = [f"pron.{next(k for k, v in _PRONOUNS.items() if chosen in v)}"]
        person = {"asmad.pron": 1, "yuzmad.pron": 2, "tad.pron": 3}.get(chosen)
        case, number = m.rng.choice(_CELLS[min(m.level, 3)])
        if person and i % 3:
            who = _doer(m, person, m.rng.choice((1, 1, 3, 2)))
            if i % 3 == 1:                         # mama pustakam
                s = m.scene(m.verb(lambda v: v.id in ("paW.v1", "dfS.v1", "A-nI.v1", "grah.v9")),
                            nouns={"object": lambda n: bool(n.groups & {"reading", "gift"})})
                return _owner_gap(m, with_owner(s, "object", who), skills) if s else None
            verb = m.verb(lambda v: any(p.role in ("recipient", "companion") or p.role == "object" and p.groups & {"person"} for p in v.places))
            role = next(p.role for p in verb.places if p.role in ("recipient", "companion", "object"))
            s = m.scene(verb, roles=[role], subject=None)
            if s is None or who.person == 3 and s.subject.pronoun:
                return None
            s = replace(s, others=tuple((p, who if p.role == role else w) for p, w in s.others))
            return ask.gap(m, s, role, skills) if s.ways(role) else None
        gender = "" if person in (1, 2) else m.rng.choice("mfn")
        return ask.noun_form(m, chosen, case, number, skills, gender)
    return plan


# ------------------------------------------------------------------ agreement, numerals

def _agree_adjective(m: Maker, i: int) -> Exercise | None:
    skills = ["agree.adj"]
    adjective = m.pick([a for a in material().adjectives.values() if m.allowed(a.id)] or list(material().adjectives.values()), lambda a: a.id)
    verb = m.verb(lambda v: any(p.role in ("object", "place", "source") for p in v.places) and not v.many)
    role = next(p.role for p in verb.places if p.role in ("object", "place", "source"))
    s = m.scene(verb, roles=[role], nouns={role: adjective.goes_with}, numbers={role: m.rng.choice((1, 1, 3, 2) if m.level > 1 else (1, 1, 3))})
    if s is None:
        return None
    s = with_adjective(s, role, adjective)
    who, cases = s.who(role)
    if len(who.genders) > 1:
        return None
    if i % 3 == 2:
        return ask.translate(m, s, [*skills, f"word:{adjective.id}"])
    before, after = s.around(role, "adjective")
    noun_case = cases[0]
    right = declined(adjective.id, who.genders[0], noun_case, who.number)
    if i % 3 == 1:
        lemma, others = declined(adjective.id, "m", 1, 1), [declined(adjective.id, g, noun_case, who.number) for g in "mfn" if g != who.genders[0]]
        fits_doer = {w for g in s.subject.genders for w in declined(adjective.id, g, 1, s.subject.number)}      # it would describe the doer
        wrong = [f[0] for f in (lemma, *others) if f and f[0] not in right and f[0] not in fits_doer]
        base = s.usual()[[r for r, _ in s.usual()].index(role)][1].split("_")
        return ask.fix(m, s, f"{before} {m.rng.choice(wrong)} {after}".strip(),
                       Bi(hi="विशेषण संज्ञा से मेल नहीं खाता।", en="The adjective does not match its noun."),
                       Bi(hi=f"{sanskrit(base[-1])} का जो लिंग, वचन और विभक्ति है, वही विशेषण की भी होगी।",
                          en=f"The adjective takes the gender, number and case of {sanskrit(base[-1])}."), skills) if wrong else None
    return ask.made(m, "fill", ask.with_word(ask.meaning(s), adjective.id), right, [*skills, f"word:{adjective.id}"], show=f"{before} ___ {after}.")


def _numerals(m: Maker, i: int) -> Exercise | None:
    entry_id = m.pick(list(material().numerals), lambda k: k)
    amount = list(material().numerals).index(entry_id) + 1
    number = min(amount, 3)
    noun = m.noun(frozenset({"person", "animal", "bird", "gift", "tree"}), lambda n: n.number(number) == number and len(n.genders) == 1 and n.counted)
    verb = m.verb(lambda v: v.id in ("dfS.v1", "A-nI.v1", "krI.v9", "gam.v1", "A-gam.v1", "DAv.v1", "has.v1"))
    if noun is None:
        return None
    who = Who(noun, number=number, count=material().numerals[entry_id], numeral=entry_id)
    role = next((p.role for p in verb.places if p.groups & noun.groups), "subject" if verb.subjects & noun.groups else "")
    s = m.scene(verb, subject=who if role == "subject" else None, nouns={role: lambda n: n.id == noun.id} if role != "subject" else {},
                numbers={role: number}, roles=[role]) if role else None
    if s is None:
        return None
    if role != "subject":
        s = replace(s, others=tuple((p, who if p.role == role else w) for p, w in s.others))
    if i % 3 == 2:
        return ask.translate(m, s, ["num.1-10", f"word:{entry_id}"])
    _, cases = s.who(role)
    before, after = s.around(role, "first")
    return ask.made(m, "fill", ask.with_word(ask.meaning(s), entry_id), declined(entry_id, noun.genders[0], cases[0], number),
                    ["num.1-10", f"word:{entry_id}"], show=f"{before} ___ {after}.")


def _agree_verb(m: Maker, i: int) -> Exercise | None:
    return _person(m.rng.choice((3, 3, 1, 2)), m.rng.choice((1, 3, 2)))(m, i + 1)


# ------------------------------------------------------------------ mistakes that Hindi leads to

def _trap(m: Maker, names: Iterable[str], skills: list[str], number: int = 1) -> Exercise | None:
    pool = list(names)
    return _TRAPS[m.rng.choice(pool)](m, skills, number) if pool else None


def _wrong_case(verbs: tuple[str, ...], role: str, wrong: int, clue: Bi, why: Bi) -> Callable[[Maker, list[str], int], Exercise | None]:
    def make(m: Maker, skills: list[str], number: int) -> Exercise | None:
        verb = m.verb(lambda v: v.id in verbs and any(p.role == role for p in v.places))
        s = m.scene(verb, roles=[role], numbers={role: number}, nouns={"object": lambda n: n.animate} if wrong == 4 else {})
        if s is None:
            return None
        who, cases = s.who(role)
        bad = declined(who.id, who.genders[0], wrong, who.number)
        if not bad or bad[0] in s.ways(role) or wrong in cases:
            return None
        return ask.fix(m, s, ask.replaced(s, role, bad[0]), clue, why, skills)
    return make


def _ne_trap(m: Maker, skills: list[str], number: int) -> Exercise | None:
    """bAlakena pustakam apaWat"""
    verb = m.verb(lambda v: v.ne and _with_people(v))
    s = m.scene(verb, lakara="lan", number=m.rng.choice((1, 3)))
    if s is None:
        return None
    bad = " ".join(declined(s.subject.id, s.subject.genders[0], 3, s.subject.number)[:1])
    return ask.fix(m, s, ask.replaced(s, "subject", bad), Bi(hi="हिन्दी के “ने” ने गलती करवा दी।", en="The Hindi ने has misled the writer."),
                   Bi(hi="ऐसी क्रिया के साथ करने वाला प्रथमा में ही रहता है। तृतीया केवल **-त** वाले रूप के साथ आती है: **बालकेन पठितम्**।",
                      en="With this kind of past the doer stays in the nominative. The instrumental goes with the form in **-त**: **बालकेन पठितम्**."), skills)


def _agreement_trap(m: Maker, s: Scene, skills: list[str]) -> Exercise | None:
    """The verb of another number: bAlakAH paWati"""
    wrong = [w for n in (1, 3) if n != s.subject.number for w in finite(s.verb.id, s.lakara, 3 if s.subject.person == 3 else s.subject.person,
                                                                        n)[:1] if w not in s.verb_forms()]
    if not wrong:
        return None
    return ask.fix(m, s, ask.replaced(s, "verb", m.rng.choice(wrong)),
                   Bi(hi="क्रिया करने वाले से मेल नहीं खाती।", en="The verb does not match the doer."),
                   Bi(hi="करने वाला एक, दो या कई हों, क्रिया का अंत भी वैसा ही बदलता है।",
                      en="One, two or many doers: the ending of the verb changes with them."), skills)


def _bhavat_trap(m: Maker, skills: list[str], number: int) -> Exercise | None:
    s = m.scene(m.verb(_with_people), subject=Who(gender=m.rng.choice("mf"), polite=True))
    if s is None:
        return None
    return ask.fix(m, s, ask.replaced(s, "verb", finite(s.verb.id, "lat", 2, 1)[0]),
                   Bi(hi="“आप” के साथ क्रिया का अंत देखिए।", en="Look at the ending of the verb after the polite “you”."),
                   Bi(hi="**भवान्** और **भवती** के साथ क्रिया “वह” वाली होती है।", en="**भवान्** and **भवती** take the “he, she” form of the verb."),
                   skills)


def _is_trap(m: Maker, skills: list[str], number: int) -> Exercise | None:
    s = m.scene(m.verb(_with_people), number=1)
    if s is None:
        return None
    return ask.fix(m, s, f"{s.text()} asti", Bi(hi="एक शब्द हिन्दी के ढंग से फ़ालतू है।", en="One word is too many; it comes from Hindi."),
                   Bi(hi="“जाता है” का “है” क्रिया के अंत में ही आ जाता है।", en="The Hindi है is already in the ending of the verb."), skills)


def _bare_trap(end: str) -> Callable[[Maker, list[str], int], Exercise | None]:
    """A word left without its visarga or its final m."""
    def make(m: Maker, skills: list[str], number: int) -> Exercise | None:
        role = "subject" if end == "H" else "object"
        s = m.scene(m.verb(lambda v: _with_people(v) and (role == "subject" or any(p.role == role for p in v.places))),
                    nouns={role: lambda n: words.entry(n.id).nominal.stem.endswith("a")})
        if s is None or not s.ways(role)[0].endswith(end):
            return None
        sign = Bi(hi="विसर्ग (ः)", en="the visarga (ः)") if end == "H" else Bi(hi="अंत का **म्** या बिंदी", en="the final **म्** or dot")
        return ask.fix(m, s, ask.replaced(s, role, s.ways(role)[0][:-1]), Bi(hi="एक चिह्न छूट गया है।", en="One sign is missing."),
                       Bi(hi=f"{sanskrit(s.ways(role)[0])}: यहाँ {sign.hi} चाहिए।", en=f"{sanskrit(s.ways(role)[0])}: it needs {sign.en}."), skills)
    return make


def _ta_trap(m: Maker, skills: list[str], number: int) -> Exercise | None:
    """bAlakaH pustakaM paWitam"""
    x = linked.turned(m, "ta")
    return _fix_linked(m, x, skills) if x else None


def _fix_linked(m: Maker, x: linked.Linked, skills: list[str]) -> Exercise | None:
    owner = next((n.id for n in material().nouns.values() if x.words[0][0] in declined(n.id, n.genders[0], 3, 1) + declined(n.id, n.genders[0], 3,
                                                                                                                            3)), "")
    wrong = linked.wrong_did(x, owner)
    if not wrong or wrong in x.answers():
        return None
    return ask.made(m, "fix", Bi(hi=f"**-त** वाले रूप के साथ करने वाला किस विभक्ति में आता है? सुधारिए: {x.meaning.hi}",
                                 en=f"Which case does the doer take with the form in **-त**? Put it right: {x.meaning.en}"),
                    x.answers(), skills, show=wrong + ".",
                    explain=Bi(hi="हिन्दी का “ने” यहाँ तृतीया है: **मया पठितम्**, मैंने पढ़ा।",
                               en="Hindi ने is the instrumental here: **मया पठितम्**, “I read”."))


def _b(hi: str, en: str) -> Bi:
    return Bi(hi=hi, en=en)


_TRAPS: dict[str, Callable[[Maker, list[str], int], Exercise | None]] = {
    "goal": _wrong_case(("gam.v1", "yA.v2"), "place", 7, _b("जाने के लक्ष्य की विभक्ति देखिए।", "Look at the case of the goal of going."),
                        _b("जहाँ जाना है, वह नियम से द्वितीया या चतुर्थी में आता है, सप्तमी में नहीं (२.३.१२)।",
                           "By rule the goal of going stands in the accusative or dative, not the locative (2.3.12).")),
    "saha": _wrong_case(("gam.v1", "krIq.v1"), "companion", 6, _b("“के साथ” की विभक्ति देखिए।", "Look at the case that goes with “with”."),
                        _b("**सह** के साथ तृतीया आती है (२.३.१९); हिन्दी के “के” से षष्ठी मत लीजिए।",
                           "**सह** goes with the instrumental (2.3.19), not with the genitive that Hindi के suggests.")),
    "give": _wrong_case(("dA.v1", "dA.v3", "kaT.v10"), "recipient", 2,
                        _b("“को” यहाँ किस विभक्ति से आएगा?", "Which case does Hindi को stand for here?"),
                        _b("जिसे दिया या सुनाया जाए, वह चतुर्थी में आता है (१.४.३२)।",
                           "The person to whom something is given or told stands in the dative (1.4.32).")),
    "please": _wrong_case(("ruc.v1",), "recipient", 1, _b("जिसे अच्छा लगता है, उसकी विभक्ति देखिए।", "Look at the case of the person who likes it."),
                          _b("जिसे कुछ अच्छा लगे, वह चतुर्थी में आता है (१.४.३३)।", "The person who is pleased stands in the dative (1.4.33).")),
    "fear": _wrong_case(("BI.v3",), "source", 3, _b("“से” यहाँ किस विभक्ति से आएगा?", "Which case does Hindi से stand for here?"),
                        _b("जिससे डर लगे, वह पञ्चमी में आता है (१.४.२५)।", "What one fears stands in the ablative (1.4.25).")),
    "from": _wrong_case(("A-gam.v1", "pat.v1", "nis-gam.v1", "ava-tF.v1"), "source", 3,
                        _b("“से” यहाँ किस विभक्ति से आएगा?", "Which case does Hindi से stand for here?"),
                        _b("जहाँ से अलग हुआ जाए, वह पञ्चमी में आता है। तृतीया साधन की है: क़लम से।",
                           "Where one comes away from stands in the ablative. The instrumental is for the means: with a pen.")),
    "ask": _wrong_case(("pracC.v6",), "object", 3, _b("जिससे पूछा जाए, उसकी विभक्ति देखिए।", "Look at the case of the person asked."),
                       _b("जिससे पूछा जाए, वह द्वितीया में आता है (१.४.५१)।", "The person asked stands in the accusative (1.4.51).")),
    "ko": _wrong_case(("dfS.v1", "A-hve.v1", "smf.v1"), "object", 4, _b("“को” यहाँ किस विभक्ति से आएगा?", "Which case does Hindi को stand for here?"),
                      _b("जिसे देखा या बुलाया जाए, वह कर्म है: द्वितीया। चतुर्थी उसकी है जिसे कुछ दिया जाए।",
                         "Someone seen or called is the object: accusative. The dative is for the one who receives.")),
    "ne": _ne_trap, "bhavat": _bhavat_trap, "is": _is_trap, "visarga": _bare_trap("H"), "dot": _bare_trap("m"), "ta": _ta_trap,
}
_CASE_TRAPS = {1: ("visarga",), 2: ("dot", "goal", "ko"), 3: ("saha",), 4: ("give", "please"), 5: ("from", "fear")}


def _governed(trap: str, verbs: tuple[str, ...], role: str, skill: str) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        s = m.scene(m.verb(lambda v: v.id in verbs and any(p.role == role for p in v.places)), roles=[role],
                    numbers={role: m.rng.choice((1, 1, 3) if m.level < 3 else (1, 2, 3))},
                    lakara=m.rng.choice(("lat", "lat", "lan") if m.level > 1 else ("lat",)))
        if s is None:
            return None
        return _cycle(i, lambda: ask.pick(m, s, role, [skill]), lambda: ask.gap(m, s, role, [skill]),
                      lambda: _trap(m, [trap], [skill]) if trap else ask.job(m, s, role, [skill]),
                      lambda: ask.translate(m, s, [skill]))
    return plan


def _trap_plan(*names: str) -> Plan:
    return lambda m, i: _trap(m, [names[i % len(names)]], [])


# ------------------------------------------------------------------ made from verbs

def _linked_plan(skill: str, krt: str, sentence: Callable[[Maker], linked.Linked | None], trap: str = "", verbs: Iterable[str] = ()) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        if i % 4 == 0:
            prefixed = {"tva": False, "ya_absolutive": True}.get(krt)
            verb = m.verb(lambda v: (not verbs or v.id in verbs) and not v.only and (prefixed is None or bool(words.entry(v.id).verb.prefixes) == prefixed))
            return ask.fixed_form(m, verb.id, krt, [skill])
        if trap and i % 4 == 3:
            return _trap(m, [trap], [skill])
        x = sentence(m)
        if x is None:
            return None
        if i % 4 == 2:
            return ask.made(m, "to_sanskrit", x.meaning, x.answers(), [skill, f"word:{x.verb}"])
        before, after = x.around()
        return ask.made(m, "fill", ask.with_word(x.meaning, x.verb), list(x.words[x.at]), [skill, f"word:{x.verb}"],
                        show=f"{before} ___ {after}".strip() + ".")
    return plan


def _passive(m: Maker, i: int) -> Exercise | None:
    if i % 3 == 0:
        verb = m.verb(lambda v: v.id in linked.TAKES_OBJECT)
        return ask.verb_form(m, verb.id, "lat", 3, m.rng.choice((1, 3)), ["voice.passive"], voice="passive")
    return _linked_plan("voice.passive", "", lambda k: linked.turned(k, "passive", k.rng.choice((1, 3))))(m, 1 + i % 2)


def _negative(m: Maker, i: int) -> Exercise | None:
    s = m.scene(m.verb(_with_people), number=m.rng.choice((1, 3)))
    if s is None:
        return None
    return ask.turn_negative(m, s, ["syntax.negation"]) if i % 2 == 0 else ask.translate(m, replace(s, negative=True), ["syntax.negation"])


def _polite(m: Maker, i: int) -> Exercise | None:
    if i % 3 == 2:
        return _trap(m, ["bhavat"], ["use.bhavat"])
    s = m.scene(m.verb(_with_people), subject=Who(gender=m.rng.choice("mf"), polite=True, number=m.rng.choice((1, 1, 3))))
    return None if s is None else ask.pick(m, s, "verb", ["use.bhavat"]) if i % 3 == 0 else ask.gap(m, s, "verb", ["use.bhavat"])


# ------------------------------------------------------------------ small words and the case they take

_SMALL = {                                         # word, groups, Hindi around the noun, English around it
    "namas.ind": ("honoured divine", "{} को नमस्कार", "salutation to {}"),
    "vinA.ind": ("person drink reading pen wealth", "{} के बिना", "without {}"),
    "prati.ind": ("place height water", "{} की ओर", "towards {}"),
    "saha.ind": ("person", "{} के साथ", "with {}"),
    "upari.ind": ("tree height seat mount", "{} के ऊपर", "on top of {}"),
    "aDas.ind": ("tree seat", "{} के नीचे", "under {}"),
    "puratas.ind": ("place honoured divine", "{} के सामने", "in front of {}"),
    "samIpe.ind": ("place height water honoured", "{} के पास", "near {}"),
}


def _small_words(ids: tuple[str, ...], skill: str) -> Plan:
    def plan(m: Maker, i: int) -> Exercise | None:
        chosen = ids[i % len(ids)]
        groups, hi, en = _SMALL[chosen]
        role = library.frames(chosen)[0]
        noun = m.noun(frozenset(groups.split()))
        who = Who(noun, number=noun.number(m.rng.choice((1, 1, 3))))
        right, small = who.forms(role.cases), words.standing(words.entry(chosen))
        hindi, _, after = hi.partition("{}")[2].strip().partition(" ")
        say = Bi(hi=f"{saying.hindi_who(who, hindi)} {after}".strip(), en=en.format(saying.english_who(who)))
        tie = "_" if chosen != "namas.ind" else " "
        if i // len(ids) % 3 == 1:
            return ask.made(m, "to_sanskrit", say, [f"{w}{tie}{small}" for w in right], [skill, f"word:{noun.id}"])
        if i // len(ids) % 3 == 2:
            allowed = {w for f in library.frames(chosen) for w in who.forms(f.cases)}
            wrong = [w for c in (6, 2, 3, 7, 1) for w in declined(who.id, who.genders[0], c, who.number)[:1] if w not in allowed]
            options = [right[0], *dict.fromkeys(wrong)][:4]
            m.rng.shuffle(options)
            return ask.made(m, "choose", say, [str(options.index(right[0]))], [skill, f"word:{noun.id}"], show=f"___ {small}",
                            options=[sanskrit(ask.written(f"{o} {small}").rsplit(" ", 1)[0]) for o in options])
        return ask.made(m, "fill", ask.with_word(say, noun.id), right, [skill, f"word:{noun.id}"], show=f"___ {small}")
    return plan


def _forms_of(skill: str, krt: str, where: Callable) -> Plan:
    """A shape of the verb by itself."""
    def plan(m: Maker, i: int) -> Exercise | None:
        verb = m.verb(lambda v: not v.only and where(words.entry(v.id).verb))
        return ask.fixed_form(m, verb.id, krt, [skill])
    return plan


def _prefixed(m: Maker, i: int) -> Exercise | None:
    """Where the a- of the past stands, and -ya in place of -tvA."""
    verb = m.verb(lambda v: bool(words.entry(v.id).verb.prefixes))
    return ask.fixed_form(m, verb.id, "ya_absolutive", ["verb.prefix"]) if i % 2 else ask.verb_form(m, verb.id, "lan", 3, m.rng.choice((1, 3)),
                                                                                                    ["verb.prefix", "tense.lan"])


# ------------------------------------------------------------------ joining

def _joining(kind: str, write: bool) -> Plan:
    skill = f"sandhi.{'write' if write else 'read'}.{kind}"

    def plan(m: Maker, i: int) -> Exercise | None:
        s = m.scene(m.verb(), lakara=m.rng.choice(("lat", "lan")), number=m.rng.choice((1, 3)))
        if s is None:
            return None
        said = [w for _, w in s.usual() if "_" not in w]
        pairs = [(a, b) for a, b in zip(said, said[1:], strict=False) if _kind_of_joint(a, b) == kind]
        for a, b in pairs:
            together, apart = [j.text for j in sandhi.join(a, b)], f"{a} {b}"
            if not together or together[0].split() == [a, b]:
                continue
            if write:
                return ask.made(m, "type_form", Bi(hi="दोनों शब्द जोड़कर लिखिए।", en="Join the two words."), together, [skill], show=apart)
            return ask.made(m, "type_form", Bi(hi="दोनों शब्द अलग-अलग लिखिए।", en="Write the two words apart."), [apart], [skill], show=together[0])
        return None
    return plan


def _kind_of_joint(a: str, b: str) -> str:
    vowels = "aAiIuUfFxeEoO"
    return "visarga" if a.endswith("H") else "vowel" if a[-1] in vowels and b[0] in vowels else "consonant" if a[-1] not in vowels else ""


def _retroflex(m: Maker, i: int) -> Exercise | None:
    """bAlakena but nfpeRa: choose or write."""
    stems = {n.id: words.entry(n.id).nominal.stem for n in material().nouns.values()}
    noun = m.pick([n for n in material().nouns.values() if set(stems[n.id]) & set("rzfF") and stems[n.id].endswith("a")], lambda n: n.id)
    case, number = m.rng.choice(((3, 1), (6, 3)))
    if i % 2:
        return ask.noun_form(m, noun.id, case, number, ["script.natva"])
    right = declined(noun.id, noun.genders[0], case, number)[0]
    wrong = right.replace("R", "n") if "R" in right else right.replace("n", "R")
    if wrong == right or wrong in declined(noun.id, noun.genders[0], case, number):
        return None
    options = [right, wrong]
    m.rng.shuffle(options)
    return ask.made(m, "choose", Bi(hi="कौन-सी वर्तनी सही है?", en="Which spelling is right?"), [str(options.index(right))],
                    ["script.natva", f"word:{noun.id}"], options=[sanskrit(o) for o in options])


# ------------------------------------------------------------------ one word

def _word(entry_id: str) -> Plan | None:
    e = words.entry(entry_id)
    if e is None:
        return None

    def plan(m: Maker, i: int) -> Exercise | None:
        skills = [f"word:{entry_id}"]
        mean = partial(_meaning, m, entry_id, skills)
        if i % 3 == 0:
            return mean()
        verb = next((v for v in material().verbs.values() if v.id == entry_id), None)
        if verb:
            s = m.scene(verb, number=m.rng.choice((1, 1, 3)), lakara=m.rng.choice(("lat", "lat", "lan")) if m.level > 1 else "lat")
            return None if s is None else ask.gap(m, s, "verb", skills) if i % 3 == 1 else ask.translate(m, s, skills)
        if entry_id in material().nouns and (found := _scene_with(m, entry_id)):
            return ask.gap(m, *found, skills) if i % 3 == 1 else ask.translate(m, found[0], skills)
        if e.nominal and e.pos in ("n", "adj"):
            case, number = m.rng.choice(_CELLS[min(m.level, 3)])
            return ask.noun_form(m, entry_id, case, number, skills, m.rng.choice(e.nominal.genders) if e.pos == "adj" else "")
        if e.verb:
            person, number = m.rng.choice(((3, 1), (3, 3), (1, 1), (2, 1)))
            return ask.verb_form(m, entry_id, m.rng.choice(("lan", "lrt", "lat")), person, number, skills)
        return mean()
    return plan


def _meaning(m: Maker, entry_id: str, skills: list[str]) -> Exercise | None:
    return ask.which_meaning(m, entry_id, _strangers(m, entry_id), skills)


def _strangers(m: Maker, entry_id: str) -> list[str]:
    """Words of the same kind that a learner of this level may know."""
    pos = entry_id.rpartition(".")[2][:1]
    pool = [w for w, level in levels().items() if level <= max(2, m.level) and w.rpartition(".")[2][:1] == pos]
    return m.rng.sample(pool, min(8, len(pool)))


# ------------------------------------------------------------------ skills with a plan of their own

def _motion(m: Maker) -> linked.Linked | None:
    return linked.did(m, "ta", m.rng.choice((1, 1, 3)))


_SINGLE: dict[str, Plan] = {
    "script.visarga": _trap_plan("visarga"), "script.anusvara": _trap_plan("dot"), "script.natva": _retroflex,
    "agree.verb": _agree_verb, "agree.adj": _agree_adjective, "hindi.gender": _agree_adjective, "use.bhavat": _polite,
    "agree.ta": _linked_plan("agree.ta", "ta",
                             lambda m: (_motion if m.rng.random() < 0.5 else lambda k: linked.turned(k, "ta", k.rng.choice((1, 3))))(m)),
    "govern.gam": _governed("goal", ("gam.v1", "yA.v2"), "place", "govern.gam"),
    "govern.pracC": _governed("ask", ("pracC.v6",), "object", "govern.pracC"),
    "govern.saha": _governed("saha", ("gam.v1", "krIq.v1"), "companion", "govern.saha"),
    "govern.dA": _governed("give", ("dA.v1", "dA.v3", "kaT.v10"), "recipient", "govern.dA"),
    "govern.ruc": _governed("please", ("ruc.v1",), "recipient", "govern.ruc"), "govern.kruD": _governed("", ("kruD.v4",), "recipient", "govern.kruD"),
    "krt.tva": _linked_plan("krt.tva", "tva", lambda m: linked.having_done(m, "tva")),
    "krt.ya": _linked_plan("krt.ya", "ya_absolutive", lambda m: linked.having_done(m, "ya_absolutive")),
    "krt.tum": _linked_plan("krt.tum", "tum", linked.wants_to),
    "krt.ta": _linked_plan("krt.ta", "ta", lambda m: linked.turned(m, "ta", m.rng.choice((1, 3))), "ta"),
    "krt.ta-motion": _linked_plan("krt.ta-motion", "ta", _motion, verbs=linked.MOTION),
    "krt.tavat": _linked_plan("krt.tavat", "tavat", lambda m: linked.did(m, "tavat", m.rng.choice((1, 1, 3)))),
    "krt.tavya": _linked_plan("krt.tavya", "tavya", lambda m: linked.turned(m, "tavya", m.rng.choice((1, 3)))),
    "krt.aniya": _linked_plan("krt.aniya", "aniya", lambda m: linked.turned(m, "aniya")),
    "krt.at": _forms_of("krt.at", "at", lambda v: v.padas != ["A"]), "krt.ana": _forms_of("krt.ana", "ana", lambda v: v.padas == ["A"]),
    "verb.prefix": _prefixed,
    "govern.namas": _small_words(("namas.ind",), "govern.namas"),
    "govern.words": _small_words(("vinA.ind", "prati.ind", "saha.ind", "upari.ind", "aDas.ind", "puratas.ind", "samIpe.ind"), "govern.words"),
    "voice.passive": _passive, "syntax.negation": _negative, "syntax.copula": _trap_plan("is"), "num.1-10": _numerals,
    "hindi.ne": _trap_plan("ne", "ta"), "hindi.ko": _trap_plan("ko", "give", "please"), "hindi.se": _trap_plan("from", "fear", "ask"),
    "hindi.postpositions": _trap_plan("goal", "ko", "from", "saha", "give", "ask"), "hindi.idiom": _trap_plan("is", "ne", "goal", "bhavat"),
    "sandhi.write.visarga": _joining("visarga", True), "sandhi.write.vowel": _joining("vowel", True),
    "sandhi.write.consonant": _joining("consonant", True),
    "sandhi.read.visarga": _joining("visarga", False), "sandhi.read.vowel": _joining("vowel", False),
    "sandhi.read.consonant": _joining("consonant", False),
}

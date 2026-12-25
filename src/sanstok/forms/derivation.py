"""How a form came to look the way it does: building blocks, one plain sentence, then the steps.

`trace` turns Vidyut's record into steps. This module finds the record that belongs to the form, bridges the gap where
we corrected Vidyut or it knows no derivation, and writes the plain sentence.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from vidyut.prakriya import Prakriya

from ..contracts import Bi, Derivation, DerivationStep, Entry, Features, Form, NominalSpec, RuleRef, Sa, Sense, Source, sa
from . import engine, finite, krdanta, wording
from .engine import Verb
from .nominal import explain_nominal
from .trace import DOUBLING, JOINED, TENSE_RULES, Trace, steps, trace, words

_PLAIN = {"d": "t", "g": "k", "q": "w", "b": "p"}          # Vidyut gives both spellings of a final stop


def explain(entry: Entry, features: Features, text: str = "") -> Derivation:
    """Explain the usual form that `features` describe, or another permitted one named by `text` (SLP1).

    Raises ValueError when the word has no such form."""
    if entry.verb is None:
        return explain_nominal(entry, features, text) if entry.nominal else _unchanging(entry)
    verb = finite.verb_of(entry.verb)
    if features.derived and not verb.derived:
        verb = replace(verb, derived=features.derived)
    if features.lakara:
        return _finite(entry, verb, features, text)
    if features.krt or features.derived == "desiderative":
        return _krdanta(entry, verb, features, text)
    raise ValueError(f"{entry.id}: name a tense or a kind of word made from the root")


def _unchanging(entry: Entry) -> Derivation:
    about = wording.for_fixed(entry.pos)
    meaning = first_meaning(entry) or about.title
    return Derivation(form=Form(text=entry.lemma, features=Features(pos=entry.pos)), parts=[(entry.lemma, meaning)],
                      simple=about.explain, steps=[])


# ------------------------------------------------------------------ meanings

def _short(text: str) -> str:
    for mark in (";", ",", "(", "।"):
        text = text.split(mark)[0]
    return text.strip()


def first_meaning(entry: Entry) -> Bi | None:
    """The first meaning in the dictionary, cut to a few words."""
    sense = entry.senses[0] if entry.senses else None
    if sense is None or not _short(sense.en):
        return None
    return Bi(hi=_short(sense.hi) or _short(sense.en), en=_short(sense.en))


def _root_meaning(entry: Entry, verb: Verb) -> Bi:
    """What the bare root means: what the entry says, if it is the root itself; else the list of roots; else its name.
    That list has "protect" for Buj, whose BuNkte the dictionary rightly calls "eats"."""
    name, given = sa(verb.root.name), first_meaning(entry)
    if given and entry.verb and not entry.verb.prefixes and not entry.verb.derived:
        return given
    if verb.root.hi and verb.root.en:
        return Bi(hi=_short(verb.root.hi), en=_short(verb.root.en))
    return Bi(hi=name.deva, en=name.iast)


def _named(entry: Entry, verb: Verb) -> Bi:
    """“आ + गम्” (आना) / A + gam (come)."""
    name = sa(" + ".join((*verb.prefixes, verb.root.name)))
    meaning = first_meaning(entry) or (_root_meaning(entry, verb) if not verb.prefixes else None)
    if meaning is None:
        return Bi(hi=f"“{name.deva}”", en=name.iast)
    return Bi(hi=f"“{name.deva}” ({meaning.hi})", en=f"{name.iast} ({meaning.en})")


# ------------------------------------------------------------------ building blocks

_LINK = Bi(hi="बीच की ध्वनि, अपना अर्थ नहीं", en="a linking sound without a meaning of its own")
_PRESENT = Bi(hi="वर्तमान वाले रूपों की पहचान", en="the sign of the present-type forms")
_AORIST = Bi(hi="इस भूतकाल की पहचान", en="the sign of this past tense")
_PAST = Bi(hi="भूतकाल की पहचान", en="the sign of the past")
_HELPER = Bi(hi="सहायक क्रिया", en="a helping verb")
_MAY = Bi(hi="“चाहिए, हो” की पहचान", en="the sign of “should, may”")
_MEANS: dict[str, Bi] = {
    "3.1.67": Bi(hi="“किया जाता है” की पहचान", en="the sign of “is done”"),
    "3.1.33": Bi(hi="भविष्य की पहचान", en="the sign of the future"),
    "3.1.25": Bi(hi="दसवें गण की पहचान", en="the sign of class 10"),
    "3.1.26": Bi(hi="“करवाना” की पहचान", en="the sign of “make someone do”"),
    "3.1.7": Bi(hi="“चाहना” की पहचान", en="the sign of “want to”"),
    "3.1.22": Bi(hi="“बार-बार” की पहचान", en="the sign of “again and again”"),
    "6.4.71": _PAST, "6.4.72": _PAST, "3.4.102": _MAY, "3.4.103": _MAY, "3.4.104": _MAY, "3.1.66": _AORIST,
    **dict.fromkeys(("3.1.68", "3.1.69", "3.1.70", "3.1.73", "3.1.74", "3.1.76", "3.1.77", "3.1.79", "3.1.81", "3.1.82"), _PRESENT),
    **dict.fromkeys(("3.1.35", "3.1.36", "3.1.37", "3.1.38", "3.1.39", "3.1.41"),
                    Bi(hi="लम्बी क्रियाओं का जोड़", en="what longer verbs add")),
    **dict.fromkeys(("3.1.43", "3.1.44"), _AORIST), "3.1.40": _HELPER,
    **dict.fromkeys(DOUBLING, Bi(hi="धातु का दोहराया हुआ पहला टुकड़ा", en="the first sounds of the root, repeated")),
}
_PREFIX = Bi(hi="उपसर्ग, जो क्रिया का अर्थ बदलता है", en="a prefix that changes the meaning of the verb")


def _parts(entry: Entry, verb: Verb, found: Trace, last: Bi, finite_form: bool) -> list[tuple[Sa, Bi]]:
    """`last` is what the ending or the suffix says."""
    own = [p for p in found.start if p.text]
    end = found.events[-1].state[-1] if found.events else None
    out = []
    for piece in found.pieces:
        if own and piece.key == own[-1].key:
            meaning = _root_meaning(entry, verb)
        elif piece in own:
            meaning = _PREFIX
        elif end and piece.key == end.key:
            out.append((sa(piece.text if finite_form or not end.text else end.text), last))     # -ya, not the -tvA it replaced
            continue
        else:
            meaning = _MEANS.get(piece.rule, _LINK)
        out.append((sa(piece.text), meaning))
    return out


# ------------------------------------------------------------------ from the root to a text

@dataclass(frozen=True)
class _Way:
    parts: list[tuple[Sa, Bi]]
    steps: list[DerivationStep]


def _way(entry: Entry, verb: Verb, form: Form, records: Callable[[Verb], list[Prakriya]], when: str, last: Bi,
         special: dict[str, Bi]) -> _Way:
    """From the root to the form: by Vidyut's record of it; else by the record without prefixes; else by a record whose
    spelling we correct; else in one step."""
    text, found = form.text.slp1, records(verb)
    exact = [r for r in found if text in (r.text, r.text[:-1] + _PLAIN.get(r.text[-1], r.text[-1]))]
    if not exact and verb.prefixes:
        way = _way_without_prefix(entry, verb, form, records, when, last, special)
        if way:
            return way
    exact = exact or [r for r in found if text in finite.spelled(verb, (r.text,), when)]
    if not exact:
        return _ready_made(entry, verb, form, last)
    traced = trace(exact[0])
    told = steps(traced, special)
    pieces = told[-1].after.slp1 if told else verb.root.name
    way = _Way(_parts(entry, verb, traced, last, when in engine.LAKARA), [*told, *_finish(pieces, exact[0].text, text)])
    if verb.root.name == "cakz" and way.steps[0].before.slp1.endswith("KyA"):
        start = " + ".join((*verb.prefixes, "cakz"))
        way.steps.insert(0, DerivationStep(rule=RuleRef(id="2.4.54"), before=sa(start), after=way.steps[0].before, say=words("2.4.54").say))
    return way


def _way_without_prefix(entry: Entry, verb: Verb, form: Form, records: Callable[[Verb], list[Prakriya]], when: str, last: Bi,
                        special: dict[str, Bi]) -> _Way | None:
    bare, text = replace(verb, prefixes=()), form.text.slp1
    word = next((r.text for r in records(bare) if text.endswith(r.text[1:])), None)
    if word is None:
        return None
    way = _way(entry, bare, Form(text=sa(word), features=form.features), records, when, last, special)
    say = form.note if form.note and form.status != "usual" else _IN_FRONT
    join = DerivationStep(rule=None, before=sa(" + ".join((*verb.prefixes, word))), after=form.text, say=say)
    return _Way([*((sa(p), _PREFIX) for p in verb.prefixes), *way.parts], [*way.steps, join])


_IN_FRONT = Bi(hi="आगे उपसर्ग जुड़ा, और जहाँ दो ध्वनियाँ मिलीं वहाँ सन्धि हुई।", en="The prefix goes in front, and the sounds that meet are joined.")
_IN_USE = Bi(hi="लिखने में यह रूप ऐसे ही आता है।", en="This is how the form is written.")
_LEARN = Bi(hi="यह रूप साधारण नियम से नहीं बनता; इसे ऐसे ही याद रखिए।", en="This form does not follow the ordinary rules; learn it as it is.")


def _finish(pieces: str, made: str, text: str) -> list[DerivationStep]:
    """Join the pieces; one more step where we correct Vidyut's spelling (see `corrections`)."""
    out = []
    if " + " in pieces:
        out.append(DerivationStep(rule=None, before=sa(pieces), after=sa(made if made[:-1] != text[:-1] else text), say=JOINED))
    if made[:-1] != text[:-1]:
        out.append(DerivationStep(rule=None, before=sa(made), after=sa(text), say=_IN_USE))
    return out


def _ready_made(entry: Entry, verb: Verb, form: Form, last: Bi) -> _Way:
    """One step, for the forms Vidyut cannot derive: those in `corrections.ADDED`, and voices it withholds."""
    rule = form.rules[-1] if form.rules else None
    known = words(rule.id) if rule else None
    start = sa(" + ".join((*verb.prefixes, verb.root.name)))
    step = DerivationStep(rule=rule, before=start, after=form.text, say=form.note or (known.say if known else _LEARN))
    return _Way([*((sa(p), _PREFIX) for p in verb.prefixes), (sa(verb.root.name), _root_meaning(entry, verb)), (form.text, last)], [step])


# ------------------------------------------------------------------ finite verbs

def _finite(entry: Entry, verb: Verb, features: Features, text: str) -> Derivation:
    voice = features.voice or "active"
    lakara, person, number = features.lakara, features.person or 3, features.number or 1
    spec = entry.verb.model_copy(update={"derived": verb.derived})
    options = finite.conjugate_cell(spec, lakara, person, number, voice, features.pada)
    form = _pick(entry, options, text)
    who, tense = wording.WHO[person, number], wording.TENSES[lakara]
    ending = Bi(hi=f"“{who.hi}”", en=f"“{who.en}”")
    rule = next(r for r, name in TENSE_RULES.items() if name == lakara)
    special = {rule: Bi(hi=f"हमें “{tense.title.hi}” का रूप चाहिए। {tense.explain.hi}", en=f"We want the “{tense.title.en.lower()}” form. {tense.explain.en}")}

    def records(v: Verb) -> list[Prakriya]:
        return engine.finite_history(v, lakara, person, number, voice, form.features.pada or "P")

    way = _way(entry, verb, form, records, lakara, ending, _with_ending(special, ending))
    return Derivation(form=form, parts=way.parts, simple=_finite_sentence(entry, verb, form, who, tense.title, voice), steps=way.steps)


def _with_ending(special: dict[str, Bi], ending: Bi) -> dict[str, Bi]:
    told = words("3.4.78").say
    return {**special, "3.4.78": Bi(hi=f"{told.hi} यहाँ: {ending.hi}।", en=f"{told.en} Here: {ending.en}.")}


def _pick(entry: Entry, options: list[Form], text: str) -> Form:
    form = next((f for f in options if text in ("", f.text.slp1)), None)
    if form is None:
        raise ValueError(f"{entry.id} has no form {text!r} here" if text else f"{entry.id} has no such form")
    return form


def _finite_sentence(entry: Entry, verb: Verb, form: Form, who: Bi, tense: Bi, voice: str) -> Bi:
    name = _of_derived(_named(entry, verb), verb)
    hi = f"“{form.text.deva}” {name.hi} का वह रूप है जो “{tense.hi}” बताता है"
    en = f"“{form.text.iast}” is the “{tense.en.lower()}” form of {name.en}"
    if voice == "active":
        return Bi(hi=f"{hi}; काम करने वाला: “{who.hi}”।", en=f"{en}; the doer is “{who.en}”.")
    if voice == "passive":
        return Bi(hi=f"{hi}; काम जिस पर होता है: “{who.hi}”।", en=f"{en}; “{who.en}” is what the action is done to.")
    return Bi(hi=f"{hi}; यहाँ केवल काम कहा गया है, करने वाला अलग से “से” (तृतीया) में आता है।",
              en=f"{en}; it states only the action, and the doer is added with “by” (the instrumental case).")


def _of_derived(name: Bi, verb: Verb) -> Bi:
    kind = wording.DERIVED.get(verb.derived.split()[0]) if verb.derived else None
    if kind is None:
        return name
    return Bi(hi=f"{name.hi} से बनी “{kind.title.hi}” वाली क्रिया", en=f"the verb “{kind.title.en}” made from {name.en}")


# ------------------------------------------------------------------ participles, nouns, words that do not change

_FROM_FINITE = {"ya_passive": ("lat", "passive", "A"), "syat": ("lrt", "active", "P"), "syamana": ("lrt", "active", "A"),
                "ana": ("lat", "active", "A"), "": ("lat", "active", "P")}


def _krdanta(entry: Entry, verb: Verb, features: Features, text: str) -> Derivation:
    """`text` names the stem (nutta) or, with a case, the finished word (nuttam)."""
    krt = features.krt
    if krt is None:
        base, title = _wanting(entry, features)
        options = [base]
    else:
        title = wording.KRT[krt].title
        options = krdanta.nonfinite(entry.verb.model_copy(update={"derived": verb.derived}), krt)
    if not (features.case and features.number) or krt in krdanta.INDECLINABLE:
        base = _pick(entry, options, text)
        way = _stem_way(entry, verb, base, title)
        return Derivation(form=base, parts=way.parts, simple=_krdanta_sentence(entry, verb, base, title), steps=way.steps)
    if not options:
        raise ValueError(f"{entry.id} has no such form")
    for base in options:
        ending = _with_case(entry, verb, base, title, features, text)
        if ending:
            break
    else:
        raise ValueError(f"{entry.id} has no form {text!r} here")
    way, simple = _stem_way(entry, verb, base, title), _krdanta_sentence(entry, verb, base, title)
    form = ending.form.model_copy(update={"features": base.features.model_copy(update={
        "gender": ending.form.features.gender, "case": features.case, "number": features.number})})
    return Derivation(form=form, parts=[*way.parts, *ending.parts[1:]],
                      simple=Bi(hi=f"{simple.hi} {ending.simple.hi}", en=f"{simple.en} {ending.simple.en}"),
                      steps=[*way.steps, *ending.steps])


def _with_case(entry: Entry, verb: Verb, base: Form, title: Bi, features: Features, text: str) -> Derivation | None:
    """From the stem to the case, told by the nominal package. None when this stem does not give `text`."""
    krt, stem = base.features.krt, base.text.slp1
    if krt:
        spec = krdanta.nominal_spec(verb, krt, stem)
    else:
        noun = base.features.pos == "n"
        spec = NominalSpec(stem=stem, pos="n" if noun else "adj", genders=["f"] if noun else ["m", "f", "n"])
    meaning = _root_meaning(entry, verb)
    if not (krt and krt.endswith("_noun")):                         # datta "to give: done", not just "done"
        meaning = Bi(hi=f"{(first_meaning(entry) or meaning).hi}: {title.hi}", en=f"{(first_meaning(entry) or meaning).en}: {title.en}")
    sense = Sense(id="1", en=meaning.en, hi=meaning.hi, source=Source(id="sanstok"))
    word = Entry(id=entry.id, lemma=base.text, pos=spec.pos, nominal=spec, senses=[sense])
    plain = Features(pos=spec.pos, gender=features.gender or spec.genders[0], case=features.case, number=features.number)
    try:
        return explain_nominal(word, plain, text)
    except ValueError:
        return None


def _stem_way(entry: Entry, verb: Verb, base: Form, title: Bi) -> _Way:
    krt = base.features.krt or ""
    suffixes = krdanta.SUFFIXES.get(krt, ())

    def records(v: Verb) -> list[Prakriya]:
        return [r for suffix in suffixes for r in engine.krdanta_history(v, suffix)]

    if krt not in _FROM_FINITE or any(r.text == base.text.slp1 for r in records(verb)):
        return _way(entry, verb, base, records, krt, title, {})
    return _through_finite(entry, verb, base, title)


def _through_finite(entry: Entry, verb: Verb, base: Form, title: Bi) -> _Way:
    """kriyate -> kriyamARa: take the ending off the "he" form and put the suffix in its place."""
    lakara, voice, pada = _FROM_FINITE[base.features.krt or ""]
    spec = entry.verb.model_copy(update={"derived": verb.derived})
    options = [f for f in finite.conjugate_cell(spec, lakara, 3, 1, voice, pada) if f.text.slp1[:-2].rstrip("a") in base.text.slp1]
    if not options:
        return _ready_made(entry, verb, base, title)
    whole = _finite(entry, verb, options[0].features, options[0].text.slp1)
    word, stem = whole.form.text, base.text
    kept = len(word.slp1) - (2 if base.features.krt else 3)              # -te, -ti; of cikIrzati the whole -ati
    old, new = sa(word.slp1[kept:]), sa(stem.slp1[kept:])
    say = Bi(hi=f"अब “{old.deva}” की जगह “{new.deva}” आता है: अर्थ “{title.hi}”।", en=f"Now “{new.iast}” takes the place of “{old.iast}”: “{title.en}”.")
    step = DerivationStep(rule=base.rules[0] if base.rules else None, before=word, after=stem, say=say)
    return _Way([*whole.parts[:-1], (new, title)], [*whole.steps, step])


def _wanting(entry: Entry, features: Features) -> tuple[Form, Bi]:
    """cikIrzA, cikIrzu: words without a krt name of their own in the contracts."""
    noun = features.pos == "n"
    whole = finite.conjugate_cell(entry.verb.model_copy(update={"derived": "desiderative"}), "lat", 3, 1)
    if not whole:
        raise ValueError(f"{entry.id} has no such form")
    form = Form(text=sa(whole[0].text.slp1[:-3] + ("A" if noun else "u")), features=Features(pos=features.pos, derived="desiderative"),
                rules=[RuleRef(id="3.3.102" if noun else "3.2.168")])
    return form, wording.WISH if noun else wording.WISHING


def _krdanta_sentence(entry: Entry, verb: Verb, form: Form, title: Bi) -> Bi:
    """The title is a pattern, not the meaning: drazwum is "to see", not "to do". Only of kf "do" is it both."""
    name = _of_derived(_named(entry, verb), verb) if form.features.krt else _named(entry, verb)
    hi, en = f"“{form.text.deva}” {name.hi} से बना शब्द है", f"“{form.text.iast}” is made from {name.en}"
    if verb.root.name == "kf" and not verb.prefixes:
        return Bi(hi=f"{hi}; अर्थ: “{title.hi}”।", en=f"{en} and means “{title.en}”.")
    return Bi(hi=f"{hi}। इसका साँचा है “{title.hi}”; “करना” की जगह इसी क्रिया का अर्थ रखिए।",
              en=f"{en}. Its pattern is “{title.en}”; put the meaning of this verb in place of “do”.")

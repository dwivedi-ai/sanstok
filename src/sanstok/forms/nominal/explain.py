"""Why a form looks the way it does: building blocks, one sentence, then the steps."""

from __future__ import annotations

from ...contracts import Bi, Derivation, DerivationStep, Entry, Features, NominalSpec, RuleRef, sa
from . import texts
from .derive import Derived, degree_stems, feminine_of_noun, feminine_stems
from .paradigm import Made, Word, paradigm, respelled
from .tables import DEFAULT_RULE, comparative, form, superlative

# The case endings as Panini lists them (4.1.2), without the letters that only carry instructions.
_ENDINGS = ("s O as", "am O as", "A ByAm Bis", "e ByAm Byas", "as ByAm Byas", "as os Am", "i os su", "s O as")
_NO_RULE = Bi(hi="यह शब्द यहाँ अपना रूप बदल लेता है। यह रूप याद रखना होता है।",
              en="The word changes its shape here. This form has to be remembered.")


def explain_nominal(entry: Entry, features: Features, text: str = "") -> Derivation:
    """Explain the usual form of a box, or another permitted form of it named by `text` (SLP1).

    `features.degree` explains the form of the comparative or superlative. Raises ValueError when the
    entry has no such form."""
    if entry.nominal is None or not features.case or not features.number:
        raise ValueError(f"{entry.id}: need a noun-like word, a case and a number")
    spec, steps = respelled(entry.nominal), []
    if features.degree:
        more = features.degree == "comparative"
        found = degree_stems(spec.stem, spec.pos, spec.klass, not more)
        if not found:
            raise ValueError(f"{entry.id} has no {features.degree}")
        steps.append(_stem_step(spec, found[0]))
        spec = (comparative if more else superlative)(spec)[0]
    word = Word.of(spec)
    gender = "mfn" if word.genderless else features.gender or word.genders[0]
    options = paradigm(word, gender).get((features.case, features.number), ())
    made = next((m for m in options if text in ("", m.text)), None)
    if made is None:
        raise ValueError(f"{entry.id} has no form {text!r} in {gender} {features.case}.{features.number}")
    if gender == "f" and made.base.replace("-", "") != word.stem.replace("-", ""):
        steps.append(_feminine_step(spec, made.base))
    steps += _ending_steps(made, features.case, features.number)
    shown = features.model_copy(update={"gender": None if gender == "mfn" else gender, "pos": spec.pos})
    return Derivation(form=form(made, shown), parts=_parts(entry, made, features),
                      simple=_simple(entry, made, features), steps=steps)


def _stem_step(spec: NominalSpec, new: Derived) -> DerivationStep:
    return _step(new.rule, spec.stem.replace("-", ""), new.stem.replace("-", ""))


def _feminine_step(spec: NominalSpec, stem: str) -> DerivationStep:
    known = feminine_stems(spec.stem, spec.pos, spec.klass, spec.feminine) or (feminine_of_noun(spec.stem),)
    rule = next((d.rule for d in known if d.stem == stem), "4.1.4")
    return _step(rule, spec.stem.replace("-", ""), stem.replace("-", ""))


def _step(rule: str, before: str, after: str) -> DerivationStep:
    return DerivationStep(rule=RuleRef(id=rule), before=sa(before), after=sa(after), say=texts.rules()[rule][1])


def _show(stem: str, ending: str) -> str:
    return f"{stem} + {ending}" if ending else stem


def _ending_steps(made: Made, case: int, number: int) -> list[DerivationStep]:
    """The basic ending, then what the rules do to the ending and to the stem, then the sounds that meet.

    Rules that bring about one change together carry the same before and after."""
    stem, ending = made.base.replace("-", ""), _ENDINGS[case - 1].split()[number - 1]
    steps = [_step(DEFAULT_RULE, stem, _show(stem, ending))]
    kinds = {rule: texts.rules()[rule][0] for rule in made.recipe.rules}
    # A vowel that merges belongs to both sides, so then everything is shown as one change.
    # So is a pronoun shape in which stem and ending can no longer be told apart (mAm, mama).
    fused = made.recipe.ending != ending and "ending" not in kinds.values()
    together = "word" in kinds.values() or fused
    groups = [("ending", "stem", "word", "why")] if together else [("ending",), ("stem", "why")]
    now = (stem, ending)
    goals = [(made.recipe.stem, made.recipe.ending)] if together else [(stem, made.recipe.ending),
                                                                      (made.recipe.stem, made.recipe.ending)]
    for group, goal in zip(groups, goals, strict=True):
        rules = [r for r, kind in kinds.items() if kind in group]
        steps += [_step(r, _show(*now), _show(*goal)) for r in rules]
        if now != goal and not rules:
            steps.append(DerivationStep(rule=None, before=sa(_show(*now)), after=sa(_show(*goal)), say=_NO_RULE))
        now = goal
    steps += [_step(c.rule, c.before, c.after) for c in made.changes]
    if steps[-1].after.slp1 != made.text:                        # the parts simply stand side by side
        steps.append(DerivationStep(rule=None, before=steps[-1].after, after=sa(made.text), say=_JOINED))
    return steps


_JOINED = Bi(hi="दोनों टुकड़े मिलकर पूरा शब्द बन गए।", en="The two pieces together make the finished word.")


# ------------------------------------------------------------------ the short version

def _meaning(entry: Entry) -> Bi:
    """The first meaning, cut to a few words; the word itself where the dictionary has none."""
    sense = entry.senses[0] if entry.senses else None
    english = _short(sense.en) if sense and sense.en else entry.lemma.iast
    return Bi(hi=_short(sense.hi) if sense and sense.hi else entry.lemma.deva, en=english)


def _short(text: str) -> str:
    for mark in (";", ",", "(", "।"):
        text = text.split(mark)[0]
    return text.strip() or "…"


def _parts(entry: Entry, made: Made, features: Features) -> list:
    case, name = texts.CASES[features.case]
    number = texts.NUMBERS[features.number][0]
    word = (sa(made.base.replace("-", "")), _meaning(entry))
    if not made.recipe.ending:
        return [word]
    return [word, (sa(made.recipe.ending), Bi(hi=f"“{case.hi}”; {number.hi} ({name.hi})", en=f"“{case.en}”; {number.en} ({name.en})"))]


def _simple(entry: Entry, made: Made, features: Features) -> Bi:
    text, meaning = sa(made.text), _meaning(entry)
    how, number = texts.MEANING[features.case], texts.NUMBERS[features.number][0]
    if entry.pos not in ("n", "name") or meaning.hi.endswith("ा"):       # Hindi would need "बेटे से", "मेरे लिए"
        plain = texts.CASES[features.case][0]
        return Bi(hi=f"“{text.deva}” शब्द “{entry.lemma.deva}” ({meaning.hi}) का वह रूप है जो “{plain.hi}” बताता है; "
                     f"यहाँ बात {number.hi} की है।",
                  en=f"“{text.iast}” is the form of {entry.lemma.iast} ({meaning.en}) that says “{plain.en}”; "
                     f"it speaks of {number.en}.")
    return Bi(hi=f"“{text.deva}” यानी “{how.hi.replace('{}', meaning.hi)}”; यहाँ बात {number.hi} की है।",
              en=f"“{text.iast}” means “{how.en.replace('{}', meaning.en)}”; it speaks of {number.en}.")

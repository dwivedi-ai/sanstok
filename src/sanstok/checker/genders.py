"""mitrAH, puzpAH, jIvanaH: a neuter noun with masculine endings, because Hindi has only two genders; and vfkzARi, the other way round.

A question, for the form may be another word (mitraH, the sun god) or stand at the end of a compound. What counts is how often the
dictionary's words are used in each gender. Rule cards gender.hindi, gender.dictionary, hindi.neuter.
"""

from __future__ import annotations

from collections.abc import Iterator

from .. import corpus, dictionary
from .finding import Change, Finding, Repair, one
from .hindi import gender_note
from .morph import reform
from .say import GENDER, bi, explained, with_words
from .wordbuilding import other_gender
from .words import MODIFIER_KRT, S, W, agree, readings

_LONGEST = 10
_IN_USE = 50
_ENDINGS = {                                                 # ending: (what it is taken for, its number, the endings of the right gender)
    "aH": ("n", 1, "am"), "O": ("n", 2, "e"), "AH": ("n", 3, "Ani"), "An": ("n", 3, "Ani"), "Ani": ("m", 3, "AH"), "ARi": ("m", 3, "AH"),
}


def check(s: S) -> Iterator[Finding]:
    for w in s.words:
        found = _found(s, w) or other_gender(w)
        if found:
            yield found


def _found(s: S, w: W) -> Finding | None:
    after = s.words[w.i + 1] if w.i + 1 < len(s.words) else None
    if len(s.words) > _LONGEST or after is not None and after.noun and agree(w, after):      # suKaH vAyuH, "a pleasant wind"
        return None
    if w.top is None or w.pronoun or w.is_finite or w.called or not w.is_nominal or w.top.members or w.top.krt in MODIFIER_KRT:
        return None
    ending = next((x for x in _ENDINGS if w.text.endswith(x)), "")
    if not ending:
        return None
    right, number, _ = _ENDINGS[ending]
    stem = w.text.removesuffix(ending) + "a"
    entries = [e for e in dictionary.by_lemma(stem) if e.nominal]
    nouns = {g: max((e.count for e in entries if e.pos == "n" and g in e.nominal.genders), default=0) for g in "mfn"}
    other = "m" if right == "n" else "n"
    if nouns[right] < _IN_USE or nouns[other] > 0.08 * nouns[right] or max((e.count for e in entries if e.pos == "adj"), default=0) > (0.5 if len(s.words) > 2 else 0.05) * nouns[right]:
        return None
    if any(e.pos == "adj" for e in entries) and any(x is not w and x.noun and any(c in w.cells(1) for c in x.cells(1)) for x in s.words):
        return None                                          # AScaryo dohaH: "a wonderful milking"
    if w.any(lambda r: r.entry in {e.id for e in dictionary.by_lemma(r.lemma) if e.pos in ("n", "adj") and e.count > 0.05 * nouns[right]} and r.lemma != stem and not r.krt):
        return None                                          # the form belongs to another word in use
    model = next((r for r in readings(_form(stem, right)) if r.lemma == stem and r.pos == "n" and r.gender == right and r.case in (1, 2)), None)
    if model is None:
        return None
    case = 2 if ending == "An" else 1
    good = reform(w.text, model, case=case, number=number)
    used = corpus.form_count(w.text)
    if not good or used > 0.4 * corpus.form_count(good[0]) and (stem == "gfha" or used > 0.06 * nouns[right]) and not gender_note(w)[1]:
        return None                                          # gfhAH, "home", is as common as gfhARi
    note, rule = gender_note(w)
    say = with_words(f"{{w}} की संज्ञा संस्कृत में {GENDER[right].hi} है, इसलिए यह रूप {{f}} होता है।", f"In Sanskrit this noun is {GENDER[right].en}, so this form is {{f}}.", w=w.text, f=good[0])
    if note:
        say = bi(f"{say.hi} {note.hi}", f"{say.en} {note.en}")
    along = _along(s, w, right, case, number)
    return Finding(
        "agree.noun-gender", "check", w.i, with_words("{w}: इस संज्ञा का लिंग क्या है?", "{w}: what is the gender of this noun?", w=w.text),
        [with_words("शब्दकोश में देखिए कि {w} किस लिंग की संज्ञा है।", "Look up the gender of {w} in the dictionary.", w=w.text),
         bi("हिन्दी में दो ही लिंग हैं, संस्कृत में तीन। हर संज्ञा के साथ उसका लिंग भी याद करना पड़ता है।", "Hindi has two genders, Sanskrit three. The gender is learnt with each noun.")],
        explained(say, "gender.dictionary"), tuple(dict.fromkeys(("gender.dictionary", *rule, "hindi.gender"))),
        [_repair(w, good[0], along), *(_repair(w, f, _along(s, w, right, 2, number)) for f in reform(w.text, model, case=2, number=number)[:1] if case == 1 and f != good[0])],
        confidence=0.85, weight=72)


def _repair(w: W, form: str, along: list[Change]) -> Repair:
    return Repair(with_words("{w} को {f} कर दीजिए", "Change {w} to {f}", w=w.text, f=form), tuple(sorted((*along, one(w, form)), key=lambda change: change.first)))


def _form(stem: str, gender: str) -> str:
    return stem + ("m" if gender == "n" else "H")


def _along(s: S, w: W, gender: str, case: int, number: int) -> list[Change]:
    """What describes the noun changes with it: mama jIvanaH sundaraH -> jIvanaM sundaram."""
    out = []
    for a in s.words:
        if a is w or not a.known or not (a.modifier or a.pronoun and not a.personal):
            continue
        x = a.first(lambda r: r.nominal and r.case == case and r.number == number and r.gender in ("m", "f", "n"))
        if x is None or any(y is not w and y.noun and any(c[1:] == (case, number) for c in y.cells()) for y in s.words):
            continue
        good = reform(a.text, x, gender=gender)
        if good and good[0] != a.text:
            out.append(one(a, good[0]))
    return out

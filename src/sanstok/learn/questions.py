"""One exercise about one small sentence or one form. What to ask about is chosen in `drills`."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import replace

from .. import library
from ..contracts import Bi, Exercise, Features, sa
from ..text.sounds import CONSONANTS
from . import messages, words
from .messages import sanskrit
from .saying import meaning
from .scenes import Maker, Scene, declined, finite

ORDINARY = ("lat", "lan", "lrt", "lot", "vidhilin")


def written(slp1: str) -> str:
    """As it is printed: final m becomes the dot before a consonant."""
    return re.sub(rf"m(?= [{''.join(CONSONANTS)}])", "M", slp1)


def made(maker: Maker, kind: str, prompt: Bi, answers: Sequence[str], skills: Iterable[str], *, show: str = "", options: Sequence[str] = (),
         hints: Sequence[Bi] = (), explain: Bi | None = None) -> Exercise:
    return Exercise(id=f"drill:{maker.rng.getrandbits(48):012x}", kind=kind, prompt=prompt, show=sa(written(show)) if show else None,
                    options=list(options),
                    answers=[written(a) for a in answers], hints=list(hints), explain=explain, skills=list(dict.fromkeys(skills)))


def lemma(entry_id: str) -> str:
    """The word as a learner meets it: bAlakaH, gacCati."""
    e = words.entry(entry_id)
    if e.verb:
        return (finite(entry_id, "lat", 3, 1) or [e.lemma.slp1])[0]
    if e.nominal and e.pos in ("n", "adj", "name"):
        return (declined(entry_id, e.nominal.genders[0], 1, 1) or [e.lemma.slp1])[0]
    if e.pos == "pron":
        return (declined(entry_id, "m", 1, 1) or [e.lemma.slp1])[0]
    return words.standing(e)


def with_word(say: Bi, entry_id: str) -> Bi:
    word = sanskrit(lemma(entry_id))
    return Bi(hi=f"{say.hi} (शब्द: {word})", en=f"{say.en} (Word: {word})")


def _around(before: str, after: str) -> str:
    return f"{before} ___ {after}".strip() + "."


# ------------------------------------------------------------------ in a sentence

def gap(maker: Maker, scene: Scene, role: str, skills: Iterable[str]) -> Exercise:
    """Fill in the right form."""
    entry_id = scene.verb.id if role == "verb" else scene.who(role)[0].id
    before, after = scene.around(role)
    return made(maker, "fill", with_word(meaning(scene), entry_id), scene.ways(role), [*skills, f"word:{entry_id}"], show=_around(before, after))


def pick(maker: Maker, scene: Scene, role: str, skills: Iterable[str]) -> Exercise | None:
    """Choose the right form among forms of the same word."""
    right = scene.ways(role)
    wrong = _other_forms(maker, scene, role)
    if len(wrong) < 2:
        return None
    before, after = scene.around(role)
    options = [right[0], *wrong[:3]]
    maker.rng.shuffle(options)
    entry_id = scene.verb.id if role == "verb" else scene.who(role)[0].id
    return made(maker, "choose", meaning(scene), [str(options.index(right[0]))], [*skills, f"word:{entry_id}"], show=_around(before, after),
                options=[sanskrit(_before(o, after)) for o in options])


def _before(word: str, after: str) -> str:
    return word[:-1] + "M" if word.endswith("m") and after[:1] in CONSONANTS else word


def _other_forms(maker: Maker, scene: Scene, role: str) -> list[str]:
    """Forms of the word that no reading of this place permits, the likeliest confusions first."""
    allowed = set(scene.ways(role))
    if role == "verb":
        who = scene.subject
        near = [(scene.lakara, who.person, n) for n in (1, 2, 3)] + [(scene.lakara, p, who.number) for p in (1, 2, 3)]
        near += [(t, who.person, who.number) for t in ("lat", "lan", "lrt")]
        found = [w for t, p, n in near for w in finite(scene.verb.id, t, p, n)[:1]]
    else:
        who, cases = scene.who(role)
        allowed |= {w for c in tolerated(scene, role) for g in who.genders for w in declined(who.id, g, c, who.number)}
        g = who.genders[0]
        near = [(c, who.number) for c in range(1, 8) if c not in cases] + [(cases[0], n) for n in (1, 2, 3)]
        found = [w for c, n in near for w in declined(who.id, g, c, n)[:1]]
        if who.pronoun:                            # mAm and mA, never both among the options
            allowed |= set(who.forms(cases))
    out = [w for w in dict.fromkeys(found) if w not in allowed]
    maker.rng.shuffle(out)
    return out


def tolerated(scene: Scene, role: str) -> set[int]:
    """Cases that literature has, or authorities dispute, for this participant: never offered as a wrong choice."""
    kinds = {role} | ({"object", "recipient"} if role in ("object", "recipient") else set())
    return {c for f in library.frames(scene.verb.id) if f.role in kinds and f.voice in (None, "active") for c in f.cases}


def job(maker: Maker, scene: Scene, role: str, skills: Iterable[str]) -> Exercise:
    """Which job does this word do?"""
    who, cases = scene.who(role)
    way = scene.usual()[[r for r, _ in scene.usual()].index(role)][1].split("_")
    word = way[len(way) - 1 - (role == "companion")]
    others = [c for c in range(1, 8) if c not in cases and c not in tolerated(scene, role)]
    maker.rng.shuffle(others)
    chosen = [cases[0], *others[:3]]
    maker.rng.shuffle(chosen)
    say = Bi(hi=f"इस वाक्य में {sanskrit(word)} का काम क्या है?", en=f"What does {sanskrit(word)} do in this sentence?")
    return made(maker, "choose", say, [str(chosen.index(cases[0]))], [*skills, f"word:{who.id}"], show=scene.text() + ".",
                options=[f"{messages.CASES[c].hi} · {messages.CASES[c].en}" for c in chosen], explain=meaning(scene))


def translate(maker: Maker, scene: Scene, skills: Iterable[str]) -> Exercise:
    """From Hindi or English into Sanskrit, with the words to use as a hint."""
    used = [scene.subject.id if scene.subject.noun else "", *(w.id for _, w in scene.others), scene.verb.id]
    listed = ", ".join(sanskrit(lemma(w)) for w in dict.fromkeys(used) if w)
    return made(maker, "to_sanskrit", meaning(scene), scene.answers(), [*skills, f"word:{scene.verb.id}"],
                hints=[Bi(hi=f"शब्द: {listed}", en=f"Words: {listed}")])


# ------------------------------------------------------------------ change it

_TURN = {
    "lat": Bi(hi="इसे वर्तमान में लिखिए।", en="Put it into the present."),
    "lan": Bi(hi="इसे भूतकाल में लिखिए (**अपठत्** जैसा)।", en="Put it into the past (the kind of **अपठत्**)."),
    "lrt": Bi(hi="इसे भविष्य में लिखिए।", en="Put it into the future."),
    "lot": Bi(hi="इसे आज्ञा या प्रार्थना बनाइए (**पठतु** जैसा)।", en="Make it a request (the kind of **पठतु**)."),
    "vidhilin": Bi(hi="इसे “चाहिए” के अर्थ में लिखिए (**पठेत्** जैसा)।", en="Make it say “should” (the kind of **पठेत्**)."),
}
_NUMBER = {1: Bi(hi="करने वाला एक हो, तो वाक्य कैसा होगा?", en="Write it with one doer."),
           2: Bi(hi="करने वाले दो हों, तो वाक्य कैसा होगा?", en="Write it with two doers."),
           3: Bi(hi="करने वाले कई हों, तो वाक्य कैसा होगा?", en="Write it with several doers.")}


def turn_tense(maker: Maker, scene: Scene, lakara: str, skills: Iterable[str]) -> Exercise | None:
    turned = replace(scene, lakara=lakara)
    if scene.lakara == lakara or not turned.verb_forms() or scene.text() in turned.answers():
        return None
    return made(maker, "type_form", messages.join(_TURN[lakara], _bi_brackets(meaning(turned))), turned.answers(),
                [*skills, f"word:{scene.verb.id}"], show=scene.text() + ".")


def turn_number(maker: Maker, scene: Scene, number: int, skills: Iterable[str]) -> Exercise | None:
    who = scene.subject
    if who.number == number or who.noun and who.noun.number(number) != number:
        return None
    turned = replace(scene, subject=replace(who, number=number))
    if not turned.verb_forms():
        return None
    return made(maker, "type_form", messages.join(_NUMBER[number], _bi_brackets(meaning(turned))), turned.answers(),
                [*skills, f"word:{scene.verb.id}"], show=scene.text() + ".")


def turn_negative(maker: Maker, scene: Scene, skills: Iterable[str]) -> Exercise:
    turned = replace(scene, negative=True)
    say = Bi(hi="इसे “नहीं” के साथ लिखिए।", en="Say that it is not so.")
    return made(maker, "type_form", messages.join(say, _bi_brackets(meaning(turned))), turned.answers(), skills, show=scene.text() + ".")


def _bi_brackets(say: Bi) -> Bi:
    return Bi(hi=f"({say.hi})", en=f"({say.en})")


# ------------------------------------------------------------------ one form by itself

def noun_form(maker: Maker, entry_id: str, case: int, number: int, skills: Iterable[str], gender: str = "") -> Exercise | None:
    e = words.entry(entry_id)
    if e is None or e.nominal is None:
        return None
    genders = [gender] if gender else e.nominal.genders
    answers = list(dict.fromkeys(w for g in genders for w in declined(entry_id, g, case, number)))
    start = declined(entry_id, genders[0], 1, 1) or declined(entry_id, genders[0], 1, 3)
    if not answers or not start or start[0] in answers:
        return None
    job_, count = messages.CASES[case], messages.NUMBERS[number]
    which = messages.GENDERS[gender] if gender and len(e.nominal.genders) > 1 else None
    hi, en = f"{sanskrit(start[0])} का रूप लिखिए: {job_.hi}, संख्या: {count.hi}", f"Write the form of {sanskrit(start[0])}: {job_.en}, number: {count.en}"
    if which:
        hi, en = f"{hi}, {which.hi}", f"{en}, {which.en}"
    return made(maker, "type_form", Bi(hi=hi + "।", en=en + "."), answers, [*skills, f"word:{entry_id}"], show=start[0])


def verb_form(maker: Maker, entry_id: str, lakara: str, person: int, number: int, skills: Iterable[str], voice: str = "active") -> Exercise | None:
    answers, start = finite(entry_id, lakara, person, number, voice), finite(entry_id, "lat", 3, 1)
    if not answers or not start or start[0] in answers:
        return None
    who = {(1, 1): "अहम्", (1, 2): "आवाम्", (1, 3): "वयम्", (2, 1): "त्वम्", (2, 2): "युवाम्", (2, 3): "यूयम्", (3, 1): "सः", (3, 2): "तौ",
           (3, 3): "ते"}[person, number]
    time = messages.TIMES[lakara]
    passive = Bi(hi=" (कर्मवाच्य: “किया जाता है” वाला रूप)", en=" (passive: “is done”)") if voice == "passive" else Bi(hi="", en="")
    say = Bi(hi=f"{sanskrit(start[0])} से **{who}** के साथ का रूप लिखिए: {time.hi}{passive.hi}।",
             en=f"From {sanskrit(start[0])} write the form that goes with **{who}**: {time.en}{passive.en}.")
    return made(maker, "type_form", say, answers, [*skills, f"word:{entry_id}"], show=start[0])


def fixed_form(maker: Maker, entry_id: str, krt: str, skills: Iterable[str]) -> Exercise | None:
    """pItvA, Agatya, paWitum; or gataH, gatavAn, gantavyam in the usual shape."""
    e, start = words.entry(entry_id), finite(entry_id, "lat", 3, 1)
    if e is None or e.verb is None or not start:
        return None
    if krt in words.FIXED:
        answers = words.permitted(entry_id, Features(pos="ind", krt=krt))
        note = ""
    else:
        gender = "n" if krt in ("tavya", "aniya", "ya_gerundive") else "m"
        answers = words.permitted(entry_id, Features(pos="adj", krt=krt, gender=gender, case=1, number=1))
        note = messages.GENDERS[gender].hi, messages.GENDERS[gender].en
    if not answers:
        return None
    shape = messages.SHAPES[krt]
    hi, en = f"{sanskrit(start[0])} से {shape.hi} रूप लिखिए", f"From {sanskrit(start[0])} write the form: {shape.en}"
    if note:
        hi, en = f"{hi} ({note[0]}, एक)", f"{en} ({note[1]}, one)"
    return made(maker, "type_form", Bi(hi=hi + "।", en=en + "."), answers, [*skills, f"word:{entry_id}"], show=start[0])


def which_meaning(maker: Maker, entry_id: str, others: Sequence[str], skills: Iterable[str]) -> Exercise | None:
    """What does this word mean? The wrong meanings belong to words that share none with it."""
    said = _gloss(entry_id)
    if not said:
        return None
    wrong = [g for o in others if o != entry_id and not words.same_meaning(o, entry_id) and (g := _gloss(o)) and not _overlap(g, said)][:3]
    if len(wrong) < 2:
        return None
    options = [said, *dict.fromkeys(wrong)]
    maker.rng.shuffle(options)
    return made(maker, "choose", Bi(hi=f"{sanskrit(lemma(entry_id))} का अर्थ क्या है?", en=f"What does {sanskrit(lemma(entry_id))} mean?"),
                [str(options.index(said))],
                [*skills, f"word:{entry_id}"], options=options)


def _gloss(entry_id: str) -> str:
    hi, en = words.meaning(entry_id, "hi"), words.meaning(entry_id, "en")
    return " · ".join(m for m in (hi, en) if m)    # rare words have an English meaning only


def _overlap(a: str, b: str) -> bool:
    parts = [{p.strip() for x in g.split("·") for p in x.split(",")} for g in (a, b)]
    return bool(parts[0] & parts[1])


# ------------------------------------------------------------------ put it right

def fix(maker: Maker, scene: Scene, wrong: str, clue: Bi, why: Bi, skills: Iterable[str]) -> Exercise | None:
    answers = scene.answers()
    if wrong in {a.replace("_", " ") for a in answers}:
        return None
    say = Bi(hi=f"{clue.hi} सुधारिए: {meaning(scene).hi}", en=f"{clue.en} Put it right: {meaning(scene).en}")
    return made(maker, "fix", say, answers, skills, show=wrong + ".", explain=why)


def replaced(scene: Scene, role: str, word: str) -> str:
    before, after = scene.around(role)
    return f"{before} {word} {after}".strip()

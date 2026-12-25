"""Sentences around a word made from a verb: having drunk, wants to read, was read by me, is read by me."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from ..contracts import Bi, Features
from . import saying, words
from .scenes import Maker, Scene, declined, finite

WANT = "iz.v6"
_DONE_FIRST = frozenset("paW.v1 liK.v6 gam.v1 A-gam.v1 KAd.v1 Buj.v7 pA.v1 dfS.v1 krIq.v1 smf.v1 pac.v1 gE.v1 upa-viS.v6 tyaj.v1 pracC.v6 sic.v6 nis-gam.v1 ava-tF.v1"
                        " ud-sTA.v1 snA.v2 krI.v9 Sru.v1 A-nI.v1 pra-viS.v6 A-ruh.v1 A-hve.v1 nam.v1 laB.v1 rac.v10 kf.v8".split())


@dataclass(frozen=True)
class Linked:
    """Words in the usual order, each with all ways to write it. `at` is the word the exercise asks for."""
    words: tuple[tuple[str, ...], ...]
    at: int
    meaning: Bi
    verb: str                                      # entry id of the verb asked for

    @property
    def text(self) -> str:
        return " ".join(w[0] for w in self.words).replace("_", " ")

    def around(self) -> tuple[str, str]:
        said = [w[0].replace("_", " ") for w in self.words]
        return " ".join(said[: self.at]), " ".join(said[self.at + 1 :])

    def answers(self) -> list[str]:
        return [" ".join(p) for p in product(*self.words)]


def having_done(maker: Maker, krt: str) -> Linked | None:
    """jalaM pItvA bAlakaH krIqati. The same doer does both, one after the other."""
    prefixed = krt == "ya_absolutive"
    first = maker.verb(lambda v: bool(words.entry(v.id).verb.prefixes) == prefixed and v.id in _DONE_FIRST)
    then = maker.verb(lambda v: v.id in ("svap.v2", "has.v1", "nft.v4", "cint.v10", "gam.v1", "BAz.v1") and v.id != first.id)
    a = maker.scene(first)
    if a is None:
        return None
    b = maker.scene(then, subject=a.subject, roles=["place"] if then.id == "gam.v1" else [])
    forms = words.permitted(first.id, Features(pos="ind", krt=krt))
    if b is None or not forms or {w.id for _, w in a.others} & {w.id for _, w in b.others}:
        return None
    parts, at = _with_objects(a, [w for w in forms])
    hi_first = " ".join(saying.hindi_parts(a))
    stem = first.hindi
    hi = f"{hi_first} {stem}{'के' if stem.endswith('कर') else 'कर'} {saying.hindi(b)}".strip()
    en_b = saying.english(b)
    en = f"{en_b[:-1]} after {_ing(first.english[0])} {' '.join(saying.english_parts(a))}".strip() + "."
    rest = [tuple(ways) for role, ways in b.parts()]
    return Linked((*parts, *rest), at, Bi(hi=hi, en=" ".join(en.split()).replace(" .", ".")), first.id)


def wants_to(maker: Maker) -> Linked | None:
    """bAlakaH jalaM pAtum icCati"""
    verb = maker.verb(lambda v: v.wish and not v.only and v.id not in ("vas.v1", "dfS.v1"))
    a = maker.scene(verb)
    forms = words.permitted(verb.id, Features(pos="ind", krt="tum"))
    if a is None or not forms or not a.subject.noun or "person" not in a.subject.noun.groups:
        return None
    parts, at = _with_objects(a, forms)
    wants = finite(WANT, "lat", 3, a.subject.number)
    hi = f"{saying.hindi_who(a.subject)} {' '.join(saying.hindi_parts(a))} {a.verb.hindi}ना {_chahta(a)}।"
    en = f"{saying.english_who(a.subject, True)} {'wants' if a.subject.number == 1 else 'want'} to {verb.english[0]} {' '.join(saying.english_parts(a))}".strip() + "."
    return Linked((tuple(a.subject.phrase([1])), *parts, tuple(wants)), at + 1,
                  Bi(hi=" ".join(hi.split()), en=" ".join(en.split())[0].upper() + " ".join(en.split())[1:]), verb.id)


def _chahta(a: Scene) -> str:
    who = a.subject
    many = who.number > 1 or "honoured" in who.noun.groups
    return ("चाहती " if who.feminine_hindi else "चाहते " if many else "चाहता ") + ("हैं" if many else "है")


def _with_objects(a: Scene, forms: list[str]) -> tuple[list[tuple[str, ...]], int]:
    parts = [tuple(ways) for role, ways in a.parts() if role not in ("subject", "verb", "adverb")]
    return [*parts, tuple(forms)], len(parts)


def _ing(base: str) -> str:
    verb, _, rest = base.partition(" ")
    if verb == "be":
        made = "being"
    elif verb in ("sit", "run", "get", "cut"):
        made = verb + verb[-1] + "ing"
    elif verb.endswith("e") and verb != "see":
        made = verb[:-1] + "ing"
    else:
        made = verb + "ing"
    return f"{made} {rest}".strip()


# ------------------------------------------------------------------ by whom is it done?

MOTION = ("gam.v1", "A-gam.v1", "pat.v1", "nis-gam.v1", "svap.v2", "ud-sTA.v1", "ava-tF.v1")
TAKES_OBJECT = ("paW.v1", "liK.v6", "KAd.v1", "pA.v1", "dfS.v1", "pac.v1", "gE.v1", "krI.v9", "Sru.v1", "A-nI.v1", "rac.v10", "kf.v8", "tyaj.v1")


def turned(maker: Maker, shape: str, number: int = 1) -> Linked | None:
    """bAlakena pustakaM paWitam / paWyate / paWitavyam: the doer in the third case, the verb follows the thing done."""
    verb = maker.verb(lambda v: v.id in TAKES_OBJECT)
    a = maker.scene(verb, lakara="lan" if shape == "ta" else "lat", nouns={"object": lambda n: not n.animate}, numbers={"object": number})
    if a is None:
        return None
    thing = next(w for p, w in a.others if p.role == "object")
    if shape == "passive":
        forms = [(None, f) for f in finite(verb.id, "lat", 3, thing.number, "passive")]
    else:
        forms = [(g, f) for g in thing.genders for f in words.permitted(verb.id, Features(pos="adj", krt=shape, gender=g, case=1,
                                                                                          number=thing.number))]
    if not forms or len(thing.genders) > 1:        # a noun of two genders would tie its form to that of the verb
        return None
    by, what, how = tuple(a.subject.forms([3])), tuple(thing.forms([1])), tuple(dict.fromkeys(f for _, f in forms))
    if shape == "ta":
        say = Bi(hi=saying.hindi(a), en=saying.english(a))
    elif shape == "passive":
        done = saying.past(verb)[2 * thing.feminine_hindi + (thing.number > 1)]
        jata = "जाती" if thing.feminine_hindi else "जाते" if thing.number > 1 else "जाता"
        say = Bi(hi=f"{saying.hindi_who(a.subject, 'के द्वारा')} {saying.hindi_who(thing)} {done} {jata} {'हैं' if thing.number > 1 else 'है'}।",
                 en=saying.capital(f"{saying.english_who(thing)} {'are' if thing.number > 1 else 'is'} {_PARTICIPLE[verb.english[0]]} by {saying.english_who(a.subject)}"))
    else:
        should = Scene(verb, a.subject, a.others, "vidhilin")
        say = Bi(hi=saying.hindi(should), en=saying.capital(f"{saying.english_who(a.subject, True)} must {verb.english[0]} {saying.english_who(thing)}"))
    return Linked((by, what, how), 2, say, verb.id)


_PARTICIPLE = {"read": "read", "write": "written", "eat": "eaten", "drink": "drunk", "see": "seen", "cook": "cooked", "sing": "sung",
               "buy": "bought", "hear": "heard",
               "bring": "brought", "compose": "composed", "do": "done", "leave": "left"}


def did(maker: Maker, shape: str, number: int = 1) -> Linked | None:
    """bAlakaH grAmaM gataH, bAlikA pustakaM paWitavatI: the past agrees with the doer."""
    motion = shape == "ta"
    verb = maker.verb((lambda v: v.id in MOTION) if motion
                      else (lambda v: not v.liked and not v.only and v.id != "BI.v3"))
    a = maker.scene(verb, lakara="lan", roles=["place"] if verb.id == "gam.v1" else [], number=number)
    if a is None or len(a.subject.genders) > 1:
        return None
    forms = words.permitted(verb.id, Features(pos="adj", krt=shape, gender=a.subject.genders[0], case=1, number=a.subject.number))
    if not forms:
        return None
    parts = [tuple(ways) for role, ways in a.parts() if role != "verb"]
    return Linked((*parts, tuple(forms)), len(parts), saying.meaning(a), verb.id)


def wrong_did(linked: Linked, entry_id: str) -> str | None:
    """The past in -ta of a verb with an object, but the doer left in the first case: bAlakaH pustakaM paWitam."""
    e = words.entry(entry_id)
    if e is None or e.nominal is None:
        return None
    for number in (1, 2, 3):
        for g in e.nominal.genders:
            if linked.words[0][0] in declined(entry_id, g, 3, number):
                return " ".join([declined(entry_id, g, 1, number)[0], *(w[0] for w in linked.words[1:])])
    return None

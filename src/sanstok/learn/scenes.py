"""Small sentences whose words fit together: who does what, where, to whom. The drills ask about them."""

from __future__ import annotations

import random
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from itertools import product

from ..contracts import Features
from . import words
from .material import Adjective, Noun, Place, Verb, levels, material

PRONOUN_IDS = {1: "asmad.pron", 2: "yuzmad.pron", 3: "tad.pron"}
POLITE = "Bavat.pron"
MOST_ANSWERS = 96


@dataclass(frozen=True)
class Who:
    """A noun or a personal pronoun, with what belongs to it."""
    noun: Noun | None = None
    person: int = 3
    number: int = 1
    gender: str = ""                               # of a pronoun
    polite: bool = False                           # BavAn, with a "he" verb
    adjective: Adjective | None = None
    owner: Who | None = None
    count: tuple[str, str] | None = None           # a numeral in Hindi and English
    numeral: str = ""                              # its entry id

    @property
    def pronoun(self) -> bool:
        return self.noun is None

    @property
    def id(self) -> str:
        return self.noun.id if self.noun else POLITE if self.polite else PRONOUN_IDS[self.person]

    @property
    def genders(self) -> tuple[str, ...]:
        if self.noun:
            return self.noun.genders
        return (self.gender,) if self.gender else ("m",)

    @property
    def feminine_hindi(self) -> bool:
        return self.noun.hindi_feminine if self.noun else self.gender == "f"

    def forms(self, cases: Iterable[int]) -> list[str]:
        """Every permitted form in these cases, the usual one of the first case first."""
        return _unique(w for c in cases for g in self.genders for w in declined(self.id, g, c, self.number))

    def phrase(self, cases: Iterable[int]) -> list[str]:
        """With adjective, numeral and owner; the gender and case of all agree. "_" ties what must stay together."""
        out = []
        for c in cases:
            for g in self.genders:
                parts = [declined(self.id, g, c, self.number)]
                if self.adjective:
                    parts.insert(0, declined(self.adjective.id, g, c, self.number))
                if self.numeral:
                    parts.insert(0, declined(self.numeral, g, c, self.number))
                if self.owner:
                    parts.insert(0, self.owner.forms([6]))
                out += ["_".join(p) for p in product(*parts)]
        return _unique(out)


@dataclass(frozen=True)
class Scene:
    verb: Verb
    subject: Who
    others: tuple[tuple[Place, Who], ...] = ()
    lakara: str = "lat"
    negative: bool = False
    adverb: tuple[str, str, str] | None = None     # Sanskrit, Hindi, English

    # -------------------------------------------------- the words in Sanskrit

    def verb_forms(self, lakara: str = "") -> list[str]:
        return finite(self.verb.id, lakara or self.lakara, self.subject.person, self.subject.number)

    def parts(self) -> list[tuple[str, list[str]]]:
        """(role, ways to write it) in the usual order: when, who, the rest, na, verb."""
        out = [("adverb", [self.adverb[0]])] if self.adverb else []
        out.append(("subject", self.subject.phrase([1])))
        for place, who in self.others:
            out.append((place.role, [f"{w}_saha" for w in who.phrase(place.cases)] if place.role == "companion" else who.phrase(place.cases)))
        if self.verb.liked:
            out[-1], out[-2] = out[-2], out[-1]    # bAlakAya PalaM rocate
        verbs = [f"na_{v}" for v in self.verb_forms()] if self.negative else self.verb_forms()
        return [*out, ("verb", verbs)]

    def usual(self) -> list[tuple[str, str]]:
        return [(role, ways[0]) for role, ways in self.parts()]

    def text(self) -> str:
        return " ".join(way for _, way in self.usual()).replace("_", " ")

    def around(self, role: str, spot: str = "head") -> tuple[str, str]:
        """The sentence with one word taken out: what stands before it and after it. `spot` is the part of the phrase:
        the noun or verb itself, or its adjective, owner or numeral."""
        before: list[str] = []
        after: list[str] = []
        passed = False
        for r, way in self.usual():
            if r != role or passed:
                (after if passed else before).append(way)
                continue
            pieces = way.split("_")
            i = {"head": len(pieces) - 1 - (role == "companion"), "first": 0, "adjective": len(pieces) - 2 - (role == "companion")}[spot]
            before += pieces[:i]
            after += pieces[i + 1 :]
            passed = True
        return " ".join(before).replace("_", " "), " ".join(after).replace("_", " ")

    def who(self, role: str) -> tuple[Who, tuple[int, ...]]:
        if role == "subject":
            return self.subject, (1,)
        return next((w, p.cases) for p, w in self.others if p.role == role)

    def ways(self, role: str) -> list[str]:
        """The permitted forms of the word itself."""
        if role == "verb":
            return self.verb_forms()
        who, cases = self.who(role)
        genders = [g for g in who.genders if not who.adjective and not who.numeral or g == who.genders[0]]
        return _unique(w for c in cases for g in genders for w in declined(who.id, g, c, who.number))

    def answers(self) -> list[str]:
        """Every way to write the whole sentence. aham and its like may be left out."""
        parts = [ways for _, ways in self.parts()]
        if self.subject.pronoun and self.subject.person != 3:
            i = [role for role, _ in self.parts()].index("subject")
            parts[i] = [*parts[i], ""]
        return [" ".join(" ".join(p).split()) for p in product(*parts)]

    @property
    def size(self) -> int:
        n = 1
        for _, ways in self.parts():
            n *= max(1, len(ways))
        return n * (2 if self.subject.pronoun else 1)

    def words(self) -> set[str]:
        out = {self.verb.id}
        for who in (self.subject, *(w for _, w in self.others)):
            out |= {who.id, *([who.adjective.id] if who.adjective else []), *([who.owner.id] if who.owner else []),
                    *([who.numeral] if who.numeral else [])}
        return out


def _unique(items: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(items))


def declined(entry_id: str, gender: str, case: int, number: int) -> list[str]:
    e = words.entry(entry_id)
    return words.permitted(entry_id, Features(pos=e.pos, gender=gender, case=case, number=number)) if e else []


def finite(entry_id: str, lakara: str, person: int, number: int, voice: str = "active") -> list[str]:
    return words.permitted(entry_id, Features(pos="v", lakara=lakara, person=person, number=number, voice=voice))


# ------------------------------------------------------------------ making one

@dataclass
class Maker:
    """Chooses words the learner knows; the wish for a certain verb, noun or number comes from the skill."""
    rng: random.Random
    level: int = 1
    known: frozenset[str] = frozenset()
    recent: list[str] = field(default_factory=list)      # words just used, to vary

    def allowed(self, entry_id: str) -> bool:
        return entry_id in self.known or levels().get(entry_id, 9) <= self.level or entry_id in (*PRONOUN_IDS.values(), POLITE)

    def pick(self, items: Iterable, key: Callable[[object], str]) -> object | None:
        """One at random; what the learner knows already is preferred, what was just used is avoided."""
        pool = list(items)
        if not pool:
            return None
        weights = [(3 if key(x) in self.known else 1) * (0.1 if key(x) in self.recent else 1) for x in pool]
        chosen = self.rng.choices(pool, weights)[0]
        self.recent = [*self.recent[-7:], key(chosen)]
        return chosen

    def noun(self, groups: frozenset[str], where: Callable[[Noun], bool] = lambda n: True, avoid: Iterable[Who] = ()) -> Noun | None:
        taken = {x.noun.english[0] for x in avoid if x.noun}
        fitting = [n for n in material().nouns.values() if n.groups & groups and where(n) and n.english[0] not in taken]
        return self.pick([n for n in fitting if self.allowed(n.id)] or fitting, lambda n: n.id)

    def verb(self, where: Callable[[Verb], bool] = lambda v: True) -> Verb | None:
        fitting = [v for v in material().verbs.values() if where(v)]
        return self.pick([v for v in fitting if self.allowed(v.id)] or fitting, lambda v: v.id)

    def scene(self, verb: Verb, *, lakara: str = "lat", subject: Who | None = None, roles: Iterable[str] = (), number: int = 1,
              nouns: dict[str, Callable[[Noun], bool]] | None = None, numbers: dict[str, int] | None = None) -> Scene | None:
        """`roles` are the complements that must be there; those the sentence needs are always there."""
        nouns, numbers, roles = nouns or {}, numbers or {}, set(roles)
        if subject is None:
            noun = self.noun(verb.subjects, nouns.get("subject", lambda n: True))
            if noun is None:
                return None
            subject = Who(noun, number=noun.number(number))
        others: list[tuple[Place, Who]] = []
        for place in verb.places:
            if place.role not in roles and (place.role in ("companion", "instrument", "place", "source") and roles or place.role in ("companion",
                                                                                                                                     "instrument")):
                if not (place.role in ("source", "place") and not roles - {"subject", "verb"}):
                    continue
            noun = self.noun(place.groups, nouns.get(place.role, lambda n: True), [subject, *(w for _, w in others)])
            if noun is None:
                return None
            wish = numbers.get(place.role, 3 if verb.many else 1)
            others.append((place, Who(noun, number=noun.number(wish))))
        made = Scene(verb, subject, tuple(others), verb.only or lakara)
        if made.lakara in ("lot", "vidhilin") and not verb.wish:
            return None
        return made if made.verb_forms() and all(ways for _, ways in made.parts()) and made.size <= MOST_ANSWERS else None


def with_adjective(scene: Scene, role: str, adjective: Adjective) -> Scene:
    return _change(scene, role, lambda w: replace(w, adjective=adjective))


def with_owner(scene: Scene, role: str, owner: Who) -> Scene:
    return _change(scene, role, lambda w: replace(w, owner=owner))


def _change(scene: Scene, role: str, change: Callable[[Who], Who]) -> Scene:
    if role == "subject":
        return replace(scene, subject=change(scene.subject))
    return replace(scene, others=tuple((p, change(w) if p.role == role else w) for p, w in scene.others))

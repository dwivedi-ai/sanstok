"""Dictionary words as the composer uses them: the one form it would write, what the word is, how to name it."""

from __future__ import annotations

import re
from collections.abc import Iterable
from functools import lru_cache

from .. import dictionary, forms, sandhi
from ..contracts import Bi, Case, Entry, Features, Form, Gender, Krt, Lakara, NominalSpec, Number, Pada, Person, VerbSpec, Voice, sa
from ..text import deva, iast
from .agreement import Agrees
from .errors import CannotBuild
from .wording import bi

PERSON = {"asmad": 1, "yuzmad": 2}
NOMINAL_KRT = frozenset({"ta", "tavat", "at", "ana", "ya_passive", "tavya", "aniya", "ya_gerundive"})
_LIVING = frozenset({"people", "family", "animals"})
_NOT_LIVING = frozenset({"kula.n", "vaMSa.n", "gotra.n", "vivAha.n", "kuwumba.n", "parivAra.n", "nAman.n", "pakza.n", "tfRa.n", "prajA.n"})
_LIVING_WORDS = frozenset(
    "rAjan rAjYI nfpa sevaka brAhmaRa kzatriya dUta mantrin dAsa dAsI nAyaka netf sEnika vIra vEdya Silpin gopa gopAla gopI rajaka "
    "kumBakAra suvarRakAra sUda deva devI pAWaka vEjYAnika corI Bagavat praBu svAmin nAgarika Arakzaka nyAyADISa pakzin devadatta yajYadatta".split())
_USUAL_GENDER: dict[str, Gender] = {"go.n": "f"}            # the dictionary glosses it "cow"; the bull is go:m
_NUMERALS_AS_NOUNS_FROM = 20


@lru_cache(maxsize=4096)
def entry(entry_id: str) -> Entry:
    found = dictionary.get(entry_id)
    if found is None:
        raise CannotBuild(f"“{entry_id}” शब्दकोश में नहीं है।", f"“{entry_id}” is not in the dictionary.")
    return found


@lru_cache(maxsize=4096)
def verb(verb_id: str) -> tuple[Entry, VerbSpec]:
    """A verb and how to conjugate it. "pac.v1:causative" is the causative of pac: to have something cooked."""
    plain, _, derived = verb_id.partition(":")
    found = entry(plain)
    if found.verb is None:
        raise CannotBuild(f"“{found.lemma.deva}” क्रिया नहीं है।", f"{found.lemma.iast} is not a verb.")
    if derived not in ("", "causative"):
        raise CannotBuild("वाक्य में यहाँ केवल मूल क्रिया या “करवाना” वाला रूप आ सकता है।",
                          "Only the plain verb or its causative can be used here.")
    spec = found.verb if not derived else found.verb.model_copy(update={"derived": derived, "padas": []})
    return found, spec


def usual(found: Iterable[Form], what: Bi) -> Form:
    """The everyday form: the first usual one, else the first permitted one. Rare and Vedic forms are not offered."""
    kept = [f for f in found if f.status in ("usual", "permitted")]
    if not kept:
        raise CannotBuild(f"{what.hi}: यह रूप नहीं बनता, या पुस्तकों में नहीं मिला।", f"{what.en}: this form does not exist, or no grammar gives it.")
    return min(kept, key=lambda f: f.status != "usual")


# ------------------------------------------------------------------ forms

def spec_of(word: Entry) -> NominalSpec:
    if word.nominal is None:
        raise CannotBuild(f"“{word.lemma.deva}” का रूप नहीं बदलता, इसलिए वह यहाँ नहीं आ सकता।",
                          f"{word.lemma.iast} has no case forms, so it cannot stand here.")
    if word.pos in ("pron", "num") and word.nominal.feminine:
        return word.nominal.model_copy(update={"feminine": ""})   # sA, tasyAH follow no feminine stem: "tA" would give tAyAH
    return word.nominal


def noun(spec: NominalSpec, gender: Gender, case: Case, number: Number) -> Form:
    return usual(forms.decline_cell(spec, gender, case, number), _named(spec.stem))


def finite(spec: VerbSpec, lakara: Lakara, person: Person, number: Number, voice: Voice = "active", pada: Pada | None = None) -> Form:
    shown = "active" if voice == "active" else "passive"
    return usual(forms.conjugate_cell(spec, lakara, person, number, shown, pada), _named(spec.root))


def forbidden(spec: VerbSpec, person: Person, number: Number, pada: Pada | None = None) -> Form:
    """gamaH: what stands after mA (3.3.175, 6.4.74)."""
    return usual(forms.without_augment(spec, "lun", person, number, pada), _named(spec.root))


def fixed(spec: VerbSpec, krt: Krt) -> Form:
    """gatvA, gantum."""
    return usual(forms.nonfinite(spec, krt), _named(spec.root))


def participle(spec: VerbSpec, krt: Krt, gender: Gender, case: Case, number: Number) -> Form:
    stem = forms.participle(spec, krt)
    if stem is None:
        raise CannotBuild("इस क्रिया से यह रूप नहीं बनता।", "This verb does not make that form.")
    form = noun(stem, gender, case, number)
    features = form.features.model_copy(update={"pos": "adj", "krt": krt, "derived": spec.derived})
    return form.model_copy(update={"features": features})


def unchanging(word: Entry) -> Form:
    return Form(text=sa(sandhi.pausa(word.lemma.slp1)), features=Features(pos="ind"))


def _named(slp1: str) -> Bi:
    return bi(f"“{deva(slp1)}”", iast(slp1))


# ------------------------------------------------------------------ what a word is

def person_of(word: Entry) -> Person:
    return PERSON.get(word.lemma.slp1, 3)


def is_living(word: Entry) -> bool | None:
    """True for persons and animals, None when the dictionary does not tell."""
    if word.id in _NOT_LIVING:
        return False
    if word.lemma.slp1 in PERSON or word.lemma.slp1 == "Bavat":
        return True
    if word.pos == "pron":
        return None
    if word.lemma.slp1 in _LIVING_WORDS or _LIVING & set(word.topics):
        return True
    if word.pos == "name":
        return None if {"places", "water"} & set(word.topics) else True
    return False if word.topics else None


def gender_of(word: Entry, wanted: str = "") -> Gender:
    """The gender of a noun, or for a pronoun the one asked for. A pronoun without one means a man: say so with ":f"."""
    genders = spec_of(word).genders
    if wanted and (wanted in genders or word.lemma.slp1 in PERSON):
        return wanted
    if wanted:
        raise CannotBuild(f"“{word.lemma.deva}” का यह लिंग नहीं है।", f"{word.lemma.iast} does not have that gender.")
    if word.id in _USUAL_GENDER:
        return _USUAL_GENDER[word.id]
    return "m" if word.pos in ("pron", "adj") or not genders else genders[0]


def agrees(word: Entry, gender: Gender, number: Number) -> Agrees:
    return Agrees(person_of(word), number, gender, is_living(word))


def numeral(word: Entry) -> int | None:
    """The value of a number word: dvi 2, viMSati 20."""
    if word.pos != "num":
        return None
    return sandhi.number_value(word.lemma.slp1)


def counts_as_noun(value: int) -> bool:
    """From 20 on a number is itself a singular noun (notes 07 section 1)."""
    return value >= _NUMERALS_AS_NOUNS_FROM


# ------------------------------------------------------------------ naming a word in Hindi and English

_LONGEST_GLOSS = 32
_BRACKETS = re.compile(r"\s*[(\[][^)\]]*[)\]]")


@lru_cache(maxsize=4096)
def gloss(entry_id: str) -> Bi:
    """The first meaning, short: “boy”. Where no Hindi is written yet, the word itself stands for it."""
    word = entry(entry_id.partition(":")[0])
    if word.pos == "name":
        return bi(word.lemma.deva, word.lemma.iast.capitalize())
    first = word.senses[0] if word.senses else None
    return bi(_first(first.hi) if first and _first(first.hi) else word.lemma.deva,
              _first(first.en) if first and _first(first.en) else word.lemma.iast)


def _first(text: str) -> str:
    """The first meaning, without its brackets; nothing if it is a whole explanation."""
    short = re.split(r"[,;:/।]", _BRACKETS.sub("", text or ""))[0].strip()
    return short if len(short) <= _LONGEST_GLOSS else ""

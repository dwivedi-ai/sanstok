"""Finite verbs: every permitted form of every tense, person and voice, the usual one first."""

from __future__ import annotations

import re
from collections.abc import Sequence
from functools import lru_cache

from ..contracts import Bi, Cell, Features, Form, Lakara, Number, Pada, Person, RuleRef, Table, VerbSpec, Voice, sa
from . import engine, voice, wording
from .corrections import SECOND_PASSIVE, Ranked, rank, repair, with_long_vowel
from .engine import Verb
from .roots import resolve

PERSONS: tuple[Person, ...] = (3, 2, 1)          # the order of Indian school books
NUMBERS: tuple[Number, ...] = (1, 2, 3)

_NOT_LISTED = Bi(hi="नियम से यह क्रिया दूसरी तरह के प्रत्यय लेती है; ऐसा रूप कहीं-कहीं ही मिलता है।",
                 en="By rule this verb takes the other set of endings; forms like this are met here and there at most.")
_S_AORIST = ("It", "IH", "izam", "izva", "izma", "izwAm", "izuH", "izwam", "izwa", "izi", "izWAH", "izAtAm", "izata",
             "izATAm", "iDvam", "izvahi", "izmahi")


def verb_of(spec: VerbSpec) -> Verb:
    return Verb(resolve(spec), tuple(spec.prefixes), spec.derived)


def spelled(verb: Verb, texts: Sequence[str], when: str) -> tuple[str, ...]:
    """Vidyut's forms after our repairs."""
    prefix = verb.prefixes[-1] if verb.prefixes else ""
    texts = tuple(dict.fromkeys(repair(t, verb.root.upadesha, prefix, when, verb.derived) for t in texts))
    return with_long_vowel(texts, verb.root.name, when) if verb.derived == "causative" else texts


def _wanted(spec: VerbSpec, pada: Pada | None = None) -> tuple[str, ...]:
    """The voices to give. `spec.padas` describes the plain verb, so it does not bind a derived one."""
    if pada:
        return (pada,)
    return () if spec.derived else tuple(spec.padas)


def m_first(verb: Verb) -> bool:
    return any(p.endswith("m") for p in verb.prefixes)


@lru_cache(maxsize=4096)
def _withheld(verb: Verb, pada: str) -> bool:
    """Vidyut gives this verb no form at all in this voice."""
    return not any(engine.finite(verb, lakara, 3, 1, "active", pada) for lakara in ("lat", "lit", "lun"))


def _active(verb: Verb, lakara: str, person: int, number: int, pada: str, augment: bool) -> tuple[str, ...]:
    if _withheld(verb, pada):
        return engine.withheld(verb, lakara, person, number, pada, augment)
    return engine.finite(verb, lakara, person, number, "active", pada, augment)


def lacks_ay(text: str, others: tuple[str, ...], lakara: str) -> bool:
    """cintati beside cintayati; cicinta beside cintayAmAsa; acintIt beside acicintat."""
    if lakara == "lun":
        return text.endswith(_S_AORIST)
    if lakara == "ya_absolutive":
        return any(o[:m.start()] + o[m.end():] == text for o in others for m in re.finditer("ay", o))
    if lakara == "lit" and not re.search("Am(As|baB)|AYcak", text):
        return True
    return text.count("ay") < max(o.count("ay") for o in others)                  # Cadati beside CAdayati


def before_ay(verb: Verb, lakara: str = "lat") -> tuple[str, ...]:
    """vaYc- of vaYcayate: what stands before the -ay- of class 10 and of causatives. vaYcyate, vaYcita keep it whole."""
    active = [t for pada in "PA" for t in spelled(verb, _active(verb, lakara, 3, 1, pada, True), lakara)]
    return tuple(dict.fromkeys(t[:t.rindex("ay")] for t in active if "ay" in t))


@lru_cache(maxsize=16384)
def forms(verb: Verb, lakara: str, person: int, number: int, kind: str, pada: str, augment: bool = True) -> tuple[Ranked, ...]:
    if kind == "active":
        texts = spelled(verb, _active(verb, lakara, person, number, pada, augment), lakara)
    else:
        texts = spelled(verb, engine.finite(verb, lakara, person, number, kind, pada, augment), lakara)
    if not texts:
        return ()
    order = {"m_first": m_first(verb), "pada": pada}
    if verb.root.gana == 10 and not verb.derived:
        without_ay = tuple(t for t in texts if lacks_ay(t, texts, lakara))
        if kind != "active" and lakara in ("lat", "lan", "lot", "vidhilin"):      # vaYcyate before vacyate
            stems = before_ay(verb, lakara)
            without_ay = tuple(t for t in texts if not any(t.startswith(s + "y") for s in stems))
        if len(without_ay) < len(texts):                                        # cintayati before cintati
            return rank(texts, verb.root.name, lakara, behind=without_ay, behind_rule="3.1.25", **order)
    if kind != "active" and len(texts) > 1 and lakara in ("lrt", "lut", "lrn", "lun", "ashirlin"):
        plain = _active(verb, lakara, person, number, "A", augment)
        second = tuple(t for t in texts if t not in spelled(verb, plain, lakara))
        if len(second) < len(texts):                                            # karizyate before kArizyate
            return rank(texts, verb.root.name, lakara, behind=second, behind_rule="6.4.62", behind_note=SECOND_PASSIVE, **order)
    return rank(texts, verb.root.name, lakara, **order)


def _features(verb: Verb, lakara: str, person: int, number: int, kind: str, pada: str) -> Features:
    derived = "intensive" if verb.derived.startswith("intensive") else verb.derived
    return Features(pos="v", person=person, number=number, lakara=lakara, pada=pada, voice=kind, derived=derived)


def _cell_forms(verb: Verb, lakara: str, person: int, number: int, kind: str, choice: voice.Choice) -> list[Form]:
    features = _features(verb, lakara, person, number, kind, choice.pada)
    listed = kind != "active" or choice.listed
    return [Form(text=sa(r.text), features=features, status=r.status if listed else "rare",
                 rules=[RuleRef(id=x) for x in dict.fromkeys((choice.rule, r.rule)) if x],
                 note=r.note or (choice.note if listed else _NOT_LISTED))
            for r in forms(verb, lakara, person, number, kind, choice.pada)]


def _choices(verb: Verb, lakara: str, kind: str, wanted: Sequence[str]) -> tuple[voice.Choice, ...]:
    if kind != "active":
        return (voice.Choice("A", "1.3.13"),)
    return voice.in_tense(verb, lakara, tuple(wanted))


def table_id(lakara: str, pada: str, kind: str, derived: str = "") -> str:
    return ".".join(x for x in (derived, lakara, pada, kind) if x)


@lru_cache(maxsize=128)
def _tables(verb: Verb, lakara: Lakara, kind: Voice, wanted: tuple[str, ...]) -> tuple[Table, ...]:
    words = wording.passive(lakara) if kind == "passive" else wording.TENSES[lakara]
    persons, numbers = ((3,), (1,)) if kind == "impersonal" else (PERSONS, NUMBERS)
    out = []
    for choice in _choices(verb, lakara, kind, wanted):
        cells = [[Cell(features=_features(verb, lakara, p, n, kind, choice.pada), label=wording.WHO[p, n],
                       forms=_cell_forms(verb, lakara, p, n, kind, choice)) for n in numbers] for p in persons]
        if not any(cell.forms for row in cells for cell in row):
            continue
        endings = wording.IMPERSONAL if kind == "impersonal" else wording.VOICE_P if choice.pada == "P" else wording.VOICE_A
        explain = words.explain if kind == "passive" else Bi(hi=f"{words.explain.hi} {endings.hi}", en=f"{words.explain.en} {endings.en}")
        out.append(Table(id=table_id(lakara, choice.pada, kind), title=words.title, explain=explain,
                         rows=[wording.PERSONS[p] for p in persons], columns=[wording.NUMBERS[n] for n in numbers],
                         cells=cells))
    return tuple(out)


def conjugate(spec: VerbSpec, lakara: Lakara, voice: Voice = "active") -> list[Table]:
    """One table for each set of endings the verb takes; the likelier set first. Treat the tables as read-only."""
    return list(_tables(verb_of(spec), lakara, voice, _wanted(spec)))


def conjugate_cell(spec: VerbSpec, lakara: Lakara, person: Person, number: Number, voice: Voice = "active",
                   pada: Pada | None = None) -> list[Form]:
    """Every permitted form of one cell. Without `pada`, both voices where the verb has both."""
    if voice == "impersonal" and (person, number) != (3, 1):
        return []
    verb = verb_of(spec)
    found = [f for c in _choices(verb, lakara, voice, _wanted(spec, pada)) for f in _cell_forms(verb, lakara, person, number, voice, c)]
    return [f for i, f in enumerate(found) if f.text.slp1 not in {g.text.slp1 for g in found[:i]}]


def without_augment(spec: VerbSpec, lakara: Lakara = "lun", person: Person = 2, number: Number = 1,
                    pada: Pada | None = None) -> list[Form]:
    """Forms for a prohibition with mA: mA kArzIH, mA gamaH (6.4.74). With mA sma, lakara "lan" is right too (3.3.176)."""
    verb = verb_of(spec)
    note = Bi(hi="केवल “मा” के साथ: “मत करो”। इसलिए शब्द के आगे का “अ” नहीं लगता।",
              en="Only with mā, “don't”; that is why the a- in front is missing.")
    return [Form(text=sa(r.text), features=_features(verb, lakara, person, number, "active", c.pada), status=r.status,
                 rules=[RuleRef(id="6.4.74"), RuleRef(id="3.3.175" if lakara == "lun" else "3.3.176")], note=note)
            for c in _choices(verb, lakara, "active", _wanted(spec, pada))
            for r in forms(verb, lakara, person, number, "active", c.pada, augment=False)]

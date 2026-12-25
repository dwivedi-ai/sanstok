"""Word order of plain prose (notes 07 section 2). Free in Sanskrit, but a beginner needs one good order.

connective, vocative, question word, time and place, subject, companion, place, source, receiver, means, object, manner,
negation, verb. In the passive the doer comes first and the new subject stands where the object stood.
"""

from __future__ import annotations

from typing import Literal

from ..contracts import Case, Entry, Voice

Spot = Literal["first", "second", "question", "head", "before_verb", "after_verb", "beside_noun"]

HEAD, SUBJECT, OBJECT, CONTENT = 0.0, 1.0, 7.0, 8.0
_RANK = {"companion": 2.0, "place": 3.0, "source": 4.0, "recipient": 5.0, "instrument": 6.0, "other": 6.5, "causee": 6.5,
         "relation": 1.5, "object": OBJECT, "content": CONTENT}
_GOAL = 9.0
FIRST_LIKED = frozenset({"ruc", "svad"})                     # devadattAya modakaH rocate: whom it pleases comes first

_SECOND = frozenset("ca tu hi vA cet Kalu kila".split())      # these never stand first
_BESIDE_NOUN = frozenset("api eva iva".split())
_CONNECTIVE = frozenset(
    "aTa atas tatas taTApi kintu parantu param kiYca yadi yadA yatas yatra tadA tarhi evam apica anyaTA aTavA tasmAt yAvat tAvat".split())
_ASKING = frozenset("kutra kadA kaTam kutas kimarTam kva kasmAt kati kiyat kim kaccit kinnu".split())
YES_NO = frozenset("kim api kaccit".split())


def rank(role: str, case: Case, voice: Voice, subject: bool, *, root: str = "", exists: bool = False) -> float:
    if role == "time":
        return HEAD
    if voice != "active":
        if role == "agent":
            return SUBJECT
        if subject:
            return OBJECT - 0.2
    if role == "relation" or role == "recipient" and root in FIRST_LIKED or role == "place" and exists:
        return SUBJECT - 0.5
    if role == "agent":
        return SUBJECT
    if role == "place" and case in (2, 4):
        return _GOAL
    return _RANK.get(role, 6.5)


def spot(word: Entry, asked: bool) -> Spot:
    """Where a word that never changes stands in the sentence."""
    lemma, topics = word.lemma.slp1, set(word.topics)
    if asked and lemma in YES_NO or lemma in _ASKING:
        return "question"
    if lemma in _BESIDE_NOUN:
        return "beside_noun"
    if lemma in _SECOND:
        return "second"
    if lemma == "sma":
        return "after_verb"
    if lemma in _CONNECTIVE:
        return "first"
    if "time" in topics or "places" in topics:
        return "head"
    return "before_verb"


def beside(word: Entry) -> float:
    """Order of the words that go before a noun: which one, whose, how many, what kind (Apte 405)."""
    if word.lemma.slp1 in ("tad", "etad", "idam", "adas", "yad", "kim"):
        return 0.0
    if word.lemma.slp1 in ("sarva", "viSva", "uBa", "uBaya"):
        return 1.0
    return 3.0 if word.pos == "num" else 4.0


OWNER = 2.0

"""How well the words of a sentence fit together: which analysis of each word, and which way of cutting, is likeliest.

A sentence gets the best sum of small preferences: how common an analysis is for this form, whether a nominative agrees with
the verb, whether a case is one the verb calls for (`library.frames`), whether neighbours agree. The size of each preference was
learned from the analysed sentences of the corpus (`train`) and stands in weights.json, with a name one can read. This only
orders the analyses. All of them stay, and nothing here says that a sentence is right or wrong.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from functools import lru_cache
from math import log10
from pathlib import Path
from typing import Any, NamedTuple

from ..contracts import Analysis
from ..library import accepted_cases, frame_sets, frames
from .lexicon import locative_share

CLOSE = 0.7                                                  # a reading this near to the best (five times less likely) makes the sentence uncertain
WORTH_SHOWING = 1.5
NOTHING = 2.0                                                # what a word costs that has no analysis: about what one costs that has
STRAY = 0.3                                                  # what a nominative costs that agrees with no verb
_DEEP = 6                                                    # best choices of analyses kept for each way of cutting
_POSSIBLE, _FAIR, _LIKELY = -2.5, -1.0, -0.5                 # evidence of a reading that is worth a thought, of a good and of a common one
CONSIDERED = 12                                              # analyses of one word that are weighed; the rest are too rare
FLOOR = 0.0002                                               # share of a form's uses left to an analysis nobody has seen
_PLACE = 0.04                                                # gfha, vana and grAma stand in the locative this often, mitra and Pala do not
# Subjects joined by ca beside a dual or plural verb are too rare in the corpus to be learned. Counted in 20,500 sentences: such
# words are the subject 51 times in 63, and beside "be" a word that can be a nominative in their number is one 25 times in 27.
# With one word in the dual as the subject it is 54 times in 62, and the other 8 are places.
COUNTED = {
    "joined by ca, subject": 0.35, "joined by ca, no subject": -0.35,
    "the only verb with a group": 0.5, "no verb at all with a group": -0.5,
    "beside joined subjects, their predicate": 0.75, "beside joined subjects, no predicate": -0.75,
    "beside joined subjects, one more subject": -0.75,
    "beside one subject 2, their predicate": 0.75, "beside one subject 2, no predicate": -0.75,
}
WEIGHTS = Path(__file__).with_name("weights.json")

_ADJECTIVAL = {"adj", "pron", "num"}
_BE = {"as.v2", "BU.v1", "vid.v4", "vft.v1"}
_PASSIVE_KRT = {"ta", "tavya", "aniya", "ya_gerundive", "ya_passive"}


class Tag(NamedTuple):
    """The parts of an analysis that matter here."""
    kind: str                                                # v finite verb, n anything with a case, i indeclinable, ? unknown
    pos: str
    case: int
    number: int
    gender: str
    person: int
    voice: str
    lakara: str
    krt: str
    lemma: str
    entry: str
    derived: str
    evidence: float                                          # log10 of the score
    source: str


UNKNOWN = Tag("?", "", 0, 0, "", 0, "", "", "", "", "", "", 0.0, "")


def tag(a: Analysis) -> Tag:
    f = a.features
    kind = "v" if f.lakara else "n" if f.case else "i"
    return Tag(kind, f.pos, f.case or 0, f.number or 0, f.gender or "", f.person or 0, f.voice or "", f.lakara or "", f.krt or "",
               a.lemma.slp1, a.entry_id or "", f.derived, log10(max(a.score, 0.0) + FLOOR), a.source)


# ------------------------------------------------------------------ what a word calls for

@lru_cache(maxsize=4_000)
def _calls_for(entry_id: str, voice: str, derived: str) -> frozenset[int] | None:
    """Cases the word asks for beside its subject; None when the library does not know the word."""
    if not entry_id or all(one.basis == "unknown" for one in frame_sets(entry_id, derived=derived)):
        return None
    listed = frames(entry_id, derived=derived, voice=voice)
    return frozenset(case for role in {f.role for f in listed} - {"agent"} for case in accepted_cases(listed, role))


def _manner(t: Tag) -> str:
    """What sort of verb this is for the cases around it: be, passive, or active with or without an object."""
    if t.entry in _BE:
        return "be"
    wanted = _calls_for(t.entry, t.voice or "active", t.derived) if t.voice != "passive" else None
    return t.voice if wanted is None else f"{t.voice} {'with' if 2 in wanted else 'without'} object"


# ------------------------------------------------------------------ the sentence around a word

class Sketch(NamedTuple):
    """A first look at the sentence, from the likeliest analysis of each word alone."""
    verb_for: list[Tag | None]                               # the finite verb each word probably belongs to
    persons: frozenset[int]                                  # aham and tvam are there
    commands: bool                                           # a verb in the second person or imperative
    participle: bool                                         # a participle or gerundive in the nominative
    governs: list[frozenset[int]]                            # cases a neighbouring indeclinable calls for: saha, vinA, prati
    forbids: bool                                            # mA is there
    plain: list[int]                                         # the case of a word that can hardly be anything else, or 0
    pair: str                                                # a subject for a dual verb: "a" bAlakO, or rAmaH sItA ca; "a possible" mitre; "no"
    group: Group | None                                      # rAmaH sItA ca, suKaM duHKaM ca: the subject of a dual or plural verb
    only_subject: int | None                                 # mitre beside krIqataH: nothing else can be the subject
    only_verb: dict[int, str]                                # words that must be the finite verb if there is one, and what subject they find


class Group(NamedTuple):
    """Nominatives joined by ca, or one beside "be". Two of them make a dual, more a plural (1.4.21, 1.4.22)."""
    members: frozenset[int]
    number: int
    predicates: frozenset[int]                               # other words that can be a nominative in this number: mitre


def _plain_case(tags: Sequence[Tag]) -> int:
    shares: dict[int, float] = {}
    for t in tags:
        shares[t.case] = shares.get(t.case, 0.0) + 10**t.evidence
    case = max(shares, key=lambda c: shares[c], default=0)
    return case if case and shares[case] > 0.9 * sum(shares.values()) else 0


def _can_be(tags: Sequence[Tag], case: int, number: int, least: float | None = None) -> bool:
    return any(t.case == case and t.number == number and t.evidence > (least or _POSSIBLE) for t in tags)


def _finite_numbers(tags: Sequence[Tag]) -> set[int]:
    return {t.number for t in tags if t.kind == "v" and t.person == 3 and t.evidence > _POSSIBLE}


def _group(words: Sequence[Sequence[Tag]]) -> Group | None:
    """The first words joined by ca that can be the subject of a dual or plural verb of the sentence: A B ca, A ca B ca. With
    another subject at hand (bAlakO PalaM puzpaM ca KAdataH) they are none; beside "be" that other word is the predicate.
    Beside "be" a single word in the dual or plural will do: yuvAm, te."""
    verbs = {n for tags in words for n in _finite_numbers(tags)} - {1}
    be = {t.number for tags in words for t in tags if t.kind == "v" and t.entry in _BE and t.evidence > _POSSIBLE} - {1}
    ands = {i for i, tags in enumerate(words) if tags and tags[0].lemma == "ca"}
    if verbs and ands:
        for members in _joined(words, ands):
            number = min(len(members), 3)
            others = {i: tags for i, tags in enumerate(words) if i not in members and _can_be(tags, 1, number)}
            if number in verbs and (number in be or not any(_can_be(tags, 1, number, _FAIR) for tags in others.values())):
                return Group(members, number, frozenset(others))
    for number in sorted(be):
        for i, tags in enumerate(words):
            if _can_be(tags, 1, number, _LIKELY):
                return Group(frozenset([i]), number, frozenset(j for j, w in enumerate(words) if j != i and _can_be(w, 1, number)))
    return None


def _joined(words: Sequence[Sequence[Tag]], ands: set[int]) -> Iterator[frozenset[int]]:
    seen: list[int] = []
    for i, tags in enumerate(words):
        if i in ands:
            one_more = i + 2 in ands and _can_be(words[i + 1], 1, 1)                # A ca B ca
            if len(seen) > 1 and not one_more:
                yield frozenset(seen)
                seen = []
        elif _can_be(tags, 1, 1) and not any(t.kind == "v" and t.evidence > _LIKELY for t in tags):
            seen.append(i)
        elif not _can_be(tags, 6, 1):                        # nehA tasyAH BrAtA ca
            seen = []


def _only_verb(words: Sequence[Sequence[Tag]], group: Group | None) -> dict[int, str]:
    """Words that can be a finite verb or a noun (gacCataH, vadanti, pacate) where no other word is plainly a finite verb."""
    if any(_share(tags, "v") > 0.9 for tags in words if tags):
        return {}
    out = {}
    for i, tags in enumerate(words):
        if numbers := _finite_numbers(tags):
            joined = group and len(group.members) > 1 and group.number in numbers
            fits = any(_can_be(w, 1, n) for j, w in enumerate(words) if j != i for n in numbers)
            out[i] = "with a group" if joined else "with a subject" if fits else "without a subject"
    return out


def _only_subject(words: Sequence[Sequence[Tag]], verb: Tag | None) -> int | None:
    """The one word that can be the subject of this verb in the dual or plural, if it can be something else too."""
    if verb is None or verb.person != 3 or verb.number == 1:
        return None
    able = [i for i, tags in enumerate(words) if _can_be(tags, 1, verb.number)]
    return able[0] if len(able) == 1 and any(t.kind == "n" and t.case != 1 and t.evidence > _POSSIBLE for t in words[able[0]]) else None


def _share(tags: Sequence[Tag], kind: str) -> float:
    return sum(10**t.evidence for t in tags if t.kind == kind) / sum(10**t.evidence for t in tags)


def sketch(words: Sequence[Sequence[Tag]]) -> Sketch:
    top = [max(w, key=lambda t: t.evidence, default=UNKNOWN) if w else UNKNOWN for w in words]
    verbs = [i for i, t in enumerate(top) if t.kind == "v"]
    if not verbs:
        verbs = [i for i, w in enumerate(words) if any(t.kind == "v" and t.evidence > -1.5 for t in w)]
    verb_for: list[Tag | None] = []
    for i in range(len(words)):
        right = next((v for v in verbs if v >= i), None)
        v = right if right is not None else (verbs[-1] if verbs else None)
        verb_for.append(None if v is None else top[v] if top[v].kind == "v" else next(t for t in words[v] if t.kind == "v"))
    governs = []
    for i in range(len(words)):
        near = [top[j] for j in (i + 1, i - 1) if 0 <= j < len(top) and top[j].kind == "i" and not top[j].krt and top[j].entry]
        governs.append(frozenset(c for t in near for c in _calls_for(t.entry, "active", "") or ()))
    lemmas = {t.lemma for t in top}
    group = _group(words)
    return Sketch(
        verb_for, frozenset(p for p, lemma in ((1, "asmad"), (2, "yuzmad")) if any(t.lemma == lemma and t.case == 1 for t in top)),
        any(t.kind == "v" and (t.person == 2 or t.lakara == "lot") for t in top),
        any(t.krt in _PASSIVE_KRT and t.case == 1 for t in top), governs, "mA" in lemmas,
        [_plain_case(w) for w in words],
        "a" if any(t.case == 1 and t.number == 2 for t in top) or group and len(group.members) == 2
        else "a possible" if any(_can_be(w, 1, 2) for w in words) else "no",
        group, _only_subject(words, next((v for v in verb_for if v), None)) if not group else None, _only_verb(words, group),
    )


# ------------------------------------------------------------------ preferences

def alone(t: Tag, i: int, size: int, s: Sketch) -> Iterator[str]:
    """Names of the preferences that one analysis touches, whatever its neighbours are."""
    if t.source == "kosha":
        yield "only in Vidyut's list"
    if i in s.only_verb:
        yield f"{'the only verb' if t.kind == 'v' else 'no verb at all'} {s.only_verb[i]}"
    if i == s.only_subject and t.kind == "n":
        yield f"the only word that can be the subject, {'subject' if t.case == 1 else 'place' if t.case == 7 and _is_place(t.lemma) else 'something else'}"
    if s.group:
        yield from _in_a_group(t, i, s.group, s.verb_for[i])
    if t.kind == "i":
        yield f"ind {t.krt or t.pos}"
        return
    if t.kind == "v":
        yield "finite"
        yield f"finite {t.lakara}"
        yield f"finite {t.voice}"
        yield f"person {t.person}{' said' if t.person in s.persons else ''} {t.number}"
        if t.number == 2:
            yield f"dual verb with {s.pair} pair"
        if i == size - 1:
            yield "finite at the end"
        if s.forbids:
            yield f"after ma {t.lakara}"
        return
    if t.kind != "n":
        return
    verb = s.verb_for[i]
    # The names of the corpus are those of gods and heroes: few women, few subjects. A friend's name is weighed like any noun.
    pos = "n" if t.pos == "name" and t.source in ("guess", "library") else t.pos
    yield f"case {t.case} {t.number}"
    yield f"case {t.case} {pos}"
    yield f"gender {t.gender} {pos}"
    if t.krt:
        yield f"krt {t.krt}"
        yield f"krt {t.krt} {t.case}"
    if t.case == 8:
        yield f"vocative {'with a command' if s.commands else 'without'}"
        yield "vocative first" if i == 0 else "vocative inside"
    if s.governs[i]:
        yield f"neighbour {'wants' if t.case in s.governs[i] else 'does not want'} {t.case}"
    if verb is None:
        yield f"no verb {t.case}{' participle' if s.participle else ''}"
        return
    kind = _manner(verb)
    yield f"verb {kind} {t.case}"
    if t.case == 7:
        yield f"verb {kind} 7, {'a place' if _is_place(t.lemma) else 'no place'}"
    if t.case < 3:
        others = [case for j, case in enumerate(s.plain) if j != i]
        subject, object_ = ("beside" if case in others else "without" for case in (1, 2))
        yield f"case {t.case} {subject} a plain subject, {object_} a plain object, {kind}"
        if 1 not in others:
            yield f"case {t.case} {t.number} without a plain subject, verb {verb.person} {verb.number}"
    if t.case == 1 and not (s.group and len(s.group.members) > 1 and i in s.group.members):
        person = {"asmad": 1, "yuzmad": 2}.get(t.lemma, 3)
        yield f"subject number {'fits' if t.number == verb.number else 'differs'} {kind}"
        yield f"subject {t.number} verb {verb.number}"
        if person == verb.person or t.lemma in ("asmad", "yuzmad"):
            yield f"subject person {'fits' if person == verb.person else 'differs'}"
    elif t.case in (2, 3, 4, 5, 7) and (wanted := _calls_for(verb.entry, verb.voice or "active", verb.derived)) is not None:
        yield f"verb {'wants' if t.case in wanted else 'does not want'} {t.case}"


def _in_a_group(t: Tag, i: int, group: Group, verb: Tag | None) -> Iterator[str]:
    joined = len(group.members) > 1
    if i in group.members:
        if joined:
            yield f"joined by ca, {'subject' if t.case == 1 and t.number == 1 else 'no subject'}"
    elif i in group.predicates and verb is not None and verb.entry in _BE and not (t.case == 7 and _is_place(t.lemma)):
        is_one = t.case == 1 and t.number == group.number
        yield f"beside {'joined subjects' if joined else f'one subject {group.number}'}, {'their' if is_one else 'no'} predicate"
    elif joined and t.case == 1 and verb is not None and verb.entry not in _BE:
        yield "beside joined subjects, one more subject"


def _is_place(stem: str) -> bool:
    share = locative_share(stem)
    return share is None or share > _PLACE


class Shape(NamedTuple):
    """The little of a tag that matters to its neighbour."""
    kind: str
    sort: str
    case: int
    number: int
    gender: str
    manner: str


def shape(t: Tag) -> Shape:
    sort = "" if t.kind != "n" else "participle" if t.krt else "adj" if t.pos in _ADJECTIVAL else "noun"
    return Shape(t.kind, sort, t.case, t.number, t.gender, _manner(t) if t.kind == "v" else "")


@lru_cache(maxsize=10_000)
def together(a: Shape, b: Shape, near: bool) -> tuple[str, ...]:
    """Names of the preferences that two neighbours touch; indeclinables between them do not count."""
    return tuple(_together(a, b, "" if near else " apart"))


def _together(a: Shape, b: Shape, where: str) -> Iterator[str]:
    if a.kind == "n" and b.kind == "n":
        kinds = f"{a.sort}+{b.sort}"
        if a.case == b.case:
            if a.number == b.number and (a.gender == b.gender or not a.gender or not b.gender):
                yield f"agree {kinds}{where}"
                yield f"agree {a.case}"
            else:
                yield f"same case {kinds}{where}"
        else:
            yield f"cases {a.case}>{b.case}{where}"
            yield f"differ {kinds}{where}"
    elif a.kind == "n" and b.kind == "v":
        yield f"before the verb {a.case} {b.manner}{where}"
        if a.case == 1:
            yield f"subject {a.number} beside the verb {b.number}"
    elif a.kind == "v" and b.kind == "n":
        yield f"after the verb {b.case}{where}"
    elif a.kind == "v" and b.kind == "v":
        yield "two verbs"


# ------------------------------------------------------------------ the best analyses for one list of words

@lru_cache(maxsize=1)
def weights() -> dict[str, float]:
    return json.loads(WEIGHTS.read_text(encoding="utf-8")) | COUNTED


class Fit(NamedTuple):
    score: float
    chosen: list[int]


def fit(words: Sequence[Sequence[Tag]], w: dict[str, float], best: int, no_verb: float = 0.0) -> list[Fit]:
    """The best choices of one analysis per word. `words` holds the analyses that are weighed; an unknown word has none.
    `no_verb` favours a finite verb where no word is plainly one: gacCataH after bAlakO, vikasanti after puzpARi."""
    s = sketch(words)
    get = w.get
    own = [[get("evidence", 1.0) * t.evidence + sum(get(f, 0.0) for f in alone(t, i, len(words), s)) for t in tags] for i, tags in enumerate(words)]
    for i, subject in s.only_verb.items() if no_verb else ():
        likely = max(words[i], key=lambda t: t.evidence).kind == "v"
        worth = no_verb * (2 if subject == "with a group" else 1 if subject == "with a subject" or likely else 0)
        own[i] = [score + worth * (t.kind == "v") * (2 if t.number == 2 and s.pair != "no" else 1) for score, t in zip(own[i], words[i], strict=True)]
    ends: list[tuple[float, tuple[int, ...]]] = [(0.0, ())]  # one per open choice of the last word that has neighbours
    last: list[Shape] | None = None
    last_at = -1
    states: list[list[tuple[float, tuple[int, ...]]]] = [ends]
    for i, tags in enumerate(words):
        if not tags:
            states = [[(score, (*path, 0)) for score, path in state] for state in states]
            continue
        if all(t.kind == "i" for t in tags):
            order = sorted(range(len(tags)), key=lambda k: -own[i][k])[:best]
            states = [sorted(((score + own[i][k], (*path, k)) for score, path in state for k in order), reverse=True)[:best] for state in states]
            continue
        following = []
        shapes = [shape(t) for t in tags]
        for k, t in enumerate(shapes):
            found = []
            for n, state in enumerate(states):
                link = sum(get(f, 0.0) for f in together(last[n], t, last_at == i - 1)) if last is not None else 0.0
                found += [(score + link + own[i][k], (*path, k)) for score, path in state]
            found.sort(reverse=True)
            following.append(found[:best])
        states, last, last_at = following, shapes, i
    whole = sorted((x for state in states for x in state), reverse=True)[:best]
    return [Fit(score, list(path)) for score, path in whole]


# ------------------------------------------------------------------ ways of cutting

class Ranked(NamedTuple):
    score: float
    words: list[Any]
    chosen: list[int]


def order(candidates: list[tuple[float, list[Any]]], no_subject: float = 0.0) -> list[Ranked]:
    """Best first, each a reading that says something else. A candidate is the cost of its cuts and its words with their analyses.

    `no_subject` is taken off when nobody does what the verb says. Old texts leave the subject out in one sentence of four, and
    the weights know that; a learner names it: saritA paWati is "Sarita reads", not "reads by the river". It is added to what a
    nominative costs that agrees with no verb.
    """
    w = weights()
    found = []
    for cost, words in candidates:
        tags = [[tag(a) for a in analyses[:CONSIDERED]] for _, analyses in words]
        for one in fit(tags, w, _DEEP, no_subject):
            meaning = tuple((f.text, _says(t[k]) if t else None) for (f, _), t, k in zip(words, tags, one.chosen, strict=True))
            chosen = [t[k] for t, k in zip(tags, one.chosen, strict=True) if t]
            lacking = NOTHING * sum(not a for _, a in words) + no_subject * _subject_missing(chosen) + (STRAY + no_subject) * len(_strays(chosen))
            found.append((one.score - cost - lacking, meaning, words, one.chosen))
    found.sort(key=lambda x: -x[0])
    distinct: dict[tuple, Ranked] = {}
    for score, meaning, words, chosen in found:
        distinct.setdefault(meaning, Ranked(score, words, chosen))
    return list(distinct.values())


def _subject_missing(chosen: list[Tag]) -> float:
    """1 if a finite verb in the third person has no nominative in its number, 0.5 if its only object is a neuter that could be one."""
    numbers = {t.number for t in chosen if t.kind == "v" and t.person == 3 and t.voice != "impersonal"}
    if not numbers or any(t.kind == "i" and t.pos == "name" for t in chosen):        # pUnama paWati
        return 0.0
    if len(_strays(chosen)) < sum(t.case == 1 for t in chosen):
        return 0.0
    objects = [t for t in chosen if t.case == 2]
    return 0.5 if len(objects) == 1 and objects[0].gender == "n" and objects[0].number in numbers else 1.0


def _strays(chosen: list[Tag]) -> list[Tag]:
    """Nominatives in a number that no finite verb of the sentence has. In the corpus fewer than 2 sentences in 100 have one."""
    numbers = {t.number for t in chosen if t.kind == "v"}
    firsts = [t for t in chosen if t.case == 1]
    together = len(firsts) > 1 and any(n > 1 for n in numbers)                      # rAmaH lakzmaRaH ca gacCataH
    return [t for t in firsts if t.number not in numbers and not (together and t.number < max(numbers))] if numbers else []


def _says(t: Tag) -> tuple:
    """What makes a reading of a word another reading. Gender, homonyms, and whether gata is a participle or an adjective do not."""
    return (t.kind, t.lakara, t.person, t.number, t.voice) if t.kind == "v" else (t.kind, t.case, t.number)

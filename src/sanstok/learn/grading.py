"""Marking an answer.

Two promises: something correct is never called wrong, and something wrong is never called right. So there are more
than two outcomes. `verdict` reads them from a `Graded`:

    right     one of our answers, in any order, joined or apart
    also      not listed, but certainly right too (another permitted form, अहम् left out, an exact synonym)
    other     right, but not the form this exercise practises
    close     the right idea with one small slip, which is named
    unsure    we cannot tell; our answer is shown and the learner decides (`settle`)
    wrong     what differs is named
    empty, unchecked

`Graded.correct` is true for the first three only. For `unsure` it is false, but the message never says wrong, and
neither progress nor review counts it until the learner has decided.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Any, Literal

from .. import library, text
from ..contracts import Bi, Diagnostic, Exercise, Features, Graded, RuleRef, sa
from ..text.sounds import VOWELS
from . import meanings, messages, words
from .aligning import Alignment, align, in_place
from .in_place import Place, places
from .matching import Match, find
from .material import material
from .patterns import units
from .slips import FORMS, Slip, compare
from .typed import Typed, outline, plain_outline, read
from .undo import apart

Verdict = Literal["right", "also", "other", "close", "unsure", "wrong", "empty", "unchecked"]
_CODES: dict[str, Verdict] = {"answer.also": "also", "answer.other": "other", "answer.unlisted": "unsure", "answer.empty": "empty",
                              "answer.unchecked": "unchecked"}
_LEVELS = {"also": "suggestion", "other": "suggestion", "unsure": "check", "empty": "check", "unchecked": "unknown"}
_CODE_OF = {v: k for k, v in _CODES.items()}
_GOOD = ("right", "also", "other")
_ONE_WORD = {"type_form", "letter"}

checker: Callable[[str], Any] | None = None       # set by tests; otherwise sanstok.checker.check is used once it exists


@dataclass(frozen=True)
class Finding:
    """What was found, before it is put into words."""
    verdict: Verdict
    say: Bi
    slips: tuple[Slip, ...] = ()
    ours: str = ""                                 # our answer nearest to the learner's


def verdict(graded: Graded) -> Verdict:
    for d in graded.diagnostics:
        if d.code in _CODES:
            return _CODES[d.code]
    return "right" if graded.correct else "close" if graded.close else "wrong"


def settle(graded: Graded, same: bool) -> Graded:
    """The learner has compared an `unsure` answer with ours and says whether it means the same."""
    if verdict(graded) != "unsure":
        return graded
    kept = [d for d in graded.diagnostics if d.code not in _CODES]
    return graded.model_copy(update={"correct": same, "close": False, "diagnostics": kept,
                                     "verdict": "right" if same else "wrong"})


# ------------------------------------------------------------------ the one entry point

def grade(exercise: Exercise, answer: str | Sequence[Any], lang: str = "hi") -> Graded:
    """Mark one answer.

    `answer` is what the learner typed. For `choose` it is the number of the option or its text; for `match` the numbers
    of the right halves in the order of the left ones ("2,0,1"), or lines "left|right"; for `order` the sentence or the
    list of words. `lang` is the language of a meaning to show; every message comes in both.
    """
    graded = _grade(exercise, answer, lang)
    return graded.model_copy(update={"verdict": verdict(graded)})


def _grade(exercise: Exercise, answer: str | Sequence[Any], lang: str) -> Graded:
    if exercise.kind == "choose":
        return _choose(exercise, answer)
    if exercise.kind == "match":
        return _match(exercise, answer)
    given = answer if isinstance(answer, str) else " ".join(map(str, answer))
    if not re.search(r"\w", given):
        return _graded(Finding("empty", messages.EMPTY), exercise, given)
    if exercise.kind == "free_write":
        return _free(given)
    if exercise.kind == "from_sanskrit":
        return _meaning(exercise, given, lang)
    return _graded(_sanskrit(exercise, given), exercise, given)


# ------------------------------------------------------------------ choices

def _choose(exercise: Exercise, answer: str | Sequence[Any]) -> Graded:
    chosen = _numbers(answer, exercise.options)
    if not chosen:
        return _graded(Finding("empty", messages.EMPTY), exercise, "")
    good = set(chosen) <= {int(a) for a in exercise.answers}
    return Graded(correct=good, message=messages.join(messages.RIGHT if good else messages.CHOICE_WRONG, exercise.explain),
                  expected=[] if good else _options(exercise))


def _options(exercise: Exercise) -> list:
    """The right options, when they are Sanskrit; an option that is a meaning is named by `answers` alone."""
    found = []
    for a in exercise.answers:
        text = exercise.options[int(a)]
        if re.fullmatch(r"\*\*[\u0900-\u097f\s]+\*\*", text):
            found.append(sa(read(text.strip("*")).readings[0]))
    return found


def _numbers(answer: str | Sequence[Any], options: list[str]) -> list[int]:
    if isinstance(answer, str):
        typed = _bare(answer)
        if not typed.isdigit() and (found := next((i for i, o in enumerate(options) if typed in _in_each_language(o)), None)) is not None:
            return [found]
        parts: Sequence[Any] = re.findall(r"\d+", answer) if re.fullmatch(r"[\s\d,\[\]\"']+", answer) else []
    else:
        parts = answer
    numbers = [int(p) for p in parts if str(p).strip().isdigit()]
    return numbers if all(n < len(options) for n in numbers) else []


def _bare(option: str) -> str:
    return " ".join(option.replace("*", "").split())


def _in_each_language(option: str) -> set[str]:
    """An option may hold Hindi and English with " · " between them; the learner sees one or both."""
    return {_bare(option), *(_bare(part) for part in option.split(" · "))}


def _match(exercise: Exercise, answer: str | Sequence[Any]) -> Graded:
    pairs = [tuple(o.split("|", 1)) for o in exercise.options]
    made = _pairs(answer, pairs)
    if not made:
        return _graded(Finding("empty", messages.EMPTY), exercise, "")
    right = sum(any(_same_pair(m, p) for p in pairs) for m in made)
    good = right == len(pairs) == len(made)
    say = messages.RIGHT if good else messages.pairs_wrong(right, len(pairs))
    return Graded(correct=good, close=not good and right * 2 >= len(pairs) and len(pairs) > 2, message=messages.join(say, exercise.explain))


def _pairs(answer: str | Sequence[Any], pairs: list[tuple[str, ...]]) -> list[tuple[str, ...]]:
    if isinstance(answer, str) and answer.lstrip().startswith("["):
        try:
            answer = json.loads(answer)
        except ValueError:
            return []
    lines = [x for x in (answer.splitlines() if isinstance(answer, str) else answer) if isinstance(x, str) and "|" in x]
    if lines:
        return list(dict.fromkeys(tuple(part.strip() for part in line.split("|", 1)) for line in lines))
    numbers = _numbers(answer, ["|".join(p) for p in pairs])
    return [(pairs[left][0], pairs[right][1]) for left, right in enumerate(numbers)] if len(numbers) <= len(pairs) else []


def _same_pair(made: tuple[str, ...], pair: tuple[str, ...]) -> bool:
    return all(_in_each_language(a) & _in_each_language(b) for a, b in zip(made, pair, strict=True))


# ------------------------------------------------------------------ meanings and free writing

def _meaning(exercise: Exercise, given: str, lang: str) -> Graded:
    if meanings.same(given, exercise.answers):
        return Graded(correct=True, message=messages.join(messages.RIGHT, exercise.explain))
    ours = meanings.ours(exercise.answers, given, lang)
    if meanings.opposite(given, exercise.answers):
        return Graded(correct=False, message=messages.join(messages.meaning_opposite(ours), exercise.explain))
    return Graded(correct=False, message=messages.join(messages.our_meaning(ours), exercise.explain),
                  diagnostics=[_note("unsure", messages.our_meaning(ours), given)])


_MOSTLY = 0.8                                      # of the words of a free text must be known to call it right


def _free(given: str) -> Graded:
    result = _checked(given)
    if result is None:
        return Graded(correct=False, message=messages.SAVED, diagnostics=[_note("unchecked", messages.SAVED, given)])
    if result.ok and result.understood < _MOSTLY:            # "मेरा नाम अनिता है": no mistake found, but not read either
        return Graded(correct=False, message=result.summary, diagnostics=[_note("unchecked", result.summary, given), *result.diagnostics])
    return Graded(correct=result.ok, message=result.summary, diagnostics=list(result.diagnostics))


def _checked(given: str) -> Any | None:
    """What the checker says, or None while there is no checker or when it fails: grading must not depend on it."""
    check = checker
    if check is None:
        try:
            from ..checker import check               # type: ignore[import-not-found, no-redef]
        except ImportError:
            return None
    try:
        return check(given)
    except Exception:
        return None


# ------------------------------------------------------------------ Sanskrit

@dataclass(frozen=True)
class _Task:
    """One question about Sanskrit, ready to compare."""
    exercise: Exercise
    listed: list[list[list[list[str]]]]            # each answer as sentences > units > words
    typed: Typed
    fixed: bool = False                            # the order of the words is given (a gap to fill)
    before: str = ""                               # the sentence around a gap
    after: str = ""
    opens: frozenset[str] = frozenset()            # the words that stand first in the learner's sentences

    @property
    def joining(self) -> str:
        """"read": the words are to be written apart; "write": joined; "": either."""
        kinds = {s.split(".")[1] for s in self.exercise.skills if s.startswith("sandhi.")}
        if "read" in kinds and self.exercise.kind == "type_form":
            return "read"
        return "write" if kinds & {"write", "when"} and self.exercise.kind in ("type_form", "letter", "to_sanskrit", "fill") else ""


def _sanskrit(exercise: Exercise, given: str) -> Finding:
    typed = read(given)
    if not typed.readings:
        return Finding("unsure", messages.UNLISTED)
    task = replace(_task(exercise, typed), opens=_first_words(given))
    if exercise.show and exercise.kind in ("fix", "type_form"):
        unchanged = read(exercise.show.deva).readings[0]
        if unchanged in typed.readings and unchanged not in {" ".join(_words(a)) for a in task.listed}:
            return Finding("wrong", messages.UNCHANGED if exercise.kind == "fix" else messages.SAME_WORD)
    found = _listed(task) or _by_outline(task, given) or _nearest(task, given)
    unused = _unused_tiles(exercise, typed) if exercise.kind == "order" and found.verdict in ("also", "other") else []
    if unused:
        said = messages.tiles_left([sa(w).deva for w in unused])
        return Finding("close", said, tuple(Slip("missing", w) for w in unused), ours=exercise.answers[0])
    return found


def _first_words(given: str) -> frozenset[str]:
    return frozenset(r.split()[0] for part in re.split(r"[।॥|.?!\n]+", given) for r in read(part).readings)


def _unused_tiles(exercise: Exercise, typed: Typed) -> list[str]:
    """The words given that the learner did not use, if all the others stand there as given."""
    tiles = Counter(w for o in exercise.options for r in read(_bare(o)).readings[:1] for w in _tidy(r).split())
    for reading in typed.readings:
        used = Counter(_tidy(reading).split())
        if used < tiles:
            return list((tiles - used).elements())
    return []


def _task(exercise: Exercise, typed: Typed) -> _Task:
    if exercise.kind != "fill" or not exercise.show:
        if exercise.kind == "letter" and exercise.show:
            typed = Typed([*typed.readings, *(exercise.show.slp1.replace("_", t) for t in typed.readings)], typed.plain)
        return _Task(exercise, [units(_plain(a)) for a in exercise.answers], typed)
    before, _, after = (_plain(part).replace(".", " ") for part in exercise.show.slp1.partition("___"))
    filled = [_tidy(f"{before} {t} {after}") for t in typed.readings]
    listed = [[[_tidy(f"{before} {_plain(a).replace('_', ' ')} {after}").split()]] for a in exercise.answers]
    either = Typed([*filled, *typed.readings], typed.plain)      # the gap alone, or the whole sentence written out
    return _Task(exercise, listed, either, True, _tidy(before), _tidy(after))


def _plain(answer: str) -> str:
    """Only words, ties, gaps and the ends of sentences."""
    return " ".join(re.sub(r"[^A-Za-z~'_.]", " ", answer).split())


def _tidy(slp1: str) -> str:
    return " ".join(text.normalize(w) for w in slp1.split())


def _words(answer: list[list[list[str]]]) -> list[str]:
    return [text.normalize(w) for s in answer for u in s for w in u]


@lru_cache(maxsize=4096)
def _apart(answer: str, beside: frozenset[str]) -> list[list[list[str]]]:
    return [apart(sentence, beside) for sentence in json.loads(answer)]


def _taken_apart(task: _Task, answers: list[list[list[list[str]]]] | None = None) -> list[list[list[list[str]]]]:
    beside = frozenset(w for a in task.listed for w in _words(a))
    return [_apart(json.dumps(a), beside) for a in answers or task.listed]


# ------------------------------------------------------------------ is it one of our answers?

def _listed(task: _Task) -> Finding | None:
    as_written = _best(task, task.listed)
    if task.joining == "read":
        if as_written and as_written[0].joins == 0:
            return _right(task, *as_written)
        return Finding("close", messages.STILL_JOINED, ours=task.exercise.answers[0]) if as_written else None
    if as_written:
        return _right(task, *as_written)
    loose = _best(task, _taken_apart(task))
    if not loose:
        return None
    if task.joining == "write" and loose[0].joins == 0:
        return Finding("close", messages.NOT_JOINED, ours=task.exercise.answers[0])
    return _right(task, *loose)


def _best(task: _Task, answers: list[list[list[list[str]]]]) -> tuple[Match, int, str] | None:
    best: tuple[Match, int, str] | None = None
    for i, answer in enumerate(answers):
        for reading in task.typed.readings:
            m = find(answer, reading, fixed=task.fixed)
            if m and m.clean and (best is None or (m.same_order, -m.joins) > (best[0].same_order, -best[0].joins)):
                best = m, i, reading
        if best and best[0].same_order and not best[0].joins:
            break
    return best


def _right(task: _Task, m: Match, index: int, reading: str) -> Finding:
    ours = _words(task.listed[index])
    note = None
    if m.joins:
        for token in reading.split():
            if token[-1] in "aA" and token not in ("sa", "eza") and token not in ours and token + "H" in ours:
                note = messages.dropped_visarga(token, token + "H")
                break
    show_ours = task.exercise.kind == "order" and not m.same_order
    return Finding("right", messages.join(messages.RIGHT, note), ours=task.exercise.answers[index] if note or show_ours else "")


def _by_outline(task: _Task, given: str) -> Finding | None:
    """Plain Latin typing: right when it can only be our answer, otherwise the learner compares."""
    if not task.typed.plain:
        return None
    before, after = outline(task.before), outline(task.after)
    typed = plain_outline(given)
    for i, answer in enumerate(task.listed):
        ours = _words(answer)
        if typed not in (outline("".join(ours)), outline("".join(ours)).removeprefix(before).removesuffix(after)):
            continue
        gap = ours[len(task.before.split()) : len(ours) - len(task.after.split())]
        sure = task.joining == "" and all(_only_reading(w) for w in gap)
        return Finding("right" if sure else "close", messages.RIGHT if sure else messages.PLAIN, ours=task.exercise.answers[i])
    return None


@lru_cache(maxsize=4096)
def _only_reading(word: str) -> bool:
    """No other form of the same word looks the same without diacritics (bAlakaH and bAlakAH do)."""
    found = words.readings(word)
    shape = outline(word)
    return bool(found) and all(w == word or outline(w) != shape for w, _ in words.all_forms(found[0].entry_id))


# ------------------------------------------------------------------ if not, what differs?

def _nearest(task: _Task, given: str) -> Finding:
    found: list[tuple[float, int, int, Alignment]] = []
    pieces = _typed_pieces(task, given)
    answers = _taken_apart(task)
    wanted = _taken_apart(task, [units(_plain(a)) for a in task.exercise.answers]) if task.fixed else answers      # only what belongs in the gap
    for i, ours in enumerate(wanted):
        for piece in pieces:
            a = align(_words(ours), piece, task.after.split()[0] if task.after else "")
            found.append((a.cost, _differences(a), i, a))
    *_, index, best = min(found, key=lambda x: x[:3])
    known = places([[text.normalize(w) for u in s for w in u] for s in answers[index]], task.exercise.skills)
    said = _decide(task, in_place(best, known), known)
    if said.verdict == "unsure":
        said = _ask_checker(said, given)
    return replace(said, slips=said.slips or best.slips, ours=said.ours or task.exercise.answers[index])


def _differences(a: Alignment) -> int:
    """In how many ways the forms differ: liKAmi is nearer to liKAmaH (number) than to leKizyAmaH (number and tense)."""
    told = ("lakara", "voice", "person", "number", "case", "gender")
    return sum(getattr(s.want, x) != getattr(s.have, x) for s in a.slips if s.want and s.have for x in told)


def _typed_pieces(task: _Task, given: str) -> list[str]:
    if not task.fixed:
        return task.typed.readings
    start, end = task.before, task.after
    return [t.removeprefix(start).removesuffix(end).strip() for t in task.typed.readings]


def _decide(task: _Task, a: Alignment, known: dict[str, Place]) -> Finding:
    slips = [s if s.expected in known else _as_meant(s, task, a) for s in (_seen_in_sentence(s, a, task) for s in a.slips) if s is not None]
    kinds = {s.kind for s in slips}
    if not a.slips:
        return _order(task)
    if not slips:
        return Finding("also", messages.RIGHT_TOO)
    if any(s.kind in ("missing", "extra") and (s.expected or s.typed) in ("na", "mA") for s in slips):
        return Finding("wrong", messages.NEGATED, tuple(slips))
    if _impersonal(slips, a):
        return Finding("also", messages.RIGHT_TOO)
    if kinds <= {"variant", "past"} or len(slips) == 1 and _says_the_same(slips[0], a):
        return _another_right_form(a, slips, task)
    if len(slips) == 1 and _shortened(slips[0], task):
        return Finding("also", messages.join(messages.RIGHT_TOO, messages.short_before_vowel(slips[0].expected)), tuple(slips))
    if len(slips) == 1 and _gender_open(slips[0], a, task):
        return Finding("unsure", messages.join(_rest(a), messages.explain(slips[0]), messages.GENDER_OPEN), tuple(slips))
    if _speaks_to_many(slips, a, task):
        return Finding("other", messages.YOU_OPEN, tuple(slips))
    if (joined := next((s for s in slips if s.kind == "compound"), None)) and kinds <= {"compound", "missing", "extra"}:
        return Finding("unsure", messages.compound(joined.typed), (joined,))
    if other := [s for s in slips if s.kind in ("word", "unknown", "extra")]:
        return _with_other_words(task, a, slips, other)
    if "missing" in kinds and any(len(s.typed) > len(s.expected) + 3 for s in slips if s.expected):      # rAmalakzmaRO for rAmaH lakzmaRaH ca
        return Finding("unsure", messages.UNLISTED, tuple(slips))
    if len(slips) == 1 and _asks_that_it_be_done(slips[0], a):
        return Finding("unsure", messages.UNLISTED, tuple(slips))
    if len(slips) > 1 and any(_turned(s) for s in slips):       # mayA paWyate for ahaM paWAmi: perhaps the whole sentence was turned
        return Finding("unsure", messages.UNLISTED, tuple(slips))
    if len(slips) == 1 and slips[0].kind == "case" and (allowed := _case_allowed(slips[0], a)):
        return allowed
    if len(slips) > 1 and kinds == {"missing"} and a.matched:
        return Finding("wrong", messages.words_missing(len(slips)), tuple(slips))
    if len(slips) > 2 and a.matched == 0:
        return Finding("wrong", messages.SEVERAL, tuple(slips))
    small = all(s.small for s in slips)
    close = small and (len(slips) == 1 or len(slips) == 2 and (len(a.expected) > 2 or len(kinds) == 1))
    return Finding("close" if close else "wrong", messages.join(_rest(a), messages.explain_all(slips)), tuple(slips))


_NEVER_FIRST = {"ca", "vA", "tu", "hi", "cet", "iva", "eva"}


def _order(task: _Task) -> Finding:
    """Every word is ours, in an order we have not listed. Sanskrit is free there, so only what can never stand is named."""
    if task.fixed or task.opens & _NEVER_FIRST:
        return Finding("close", messages.ORDER, (Slip("order"),))
    return Finding("unsure", messages.ORDER_OPEN, (Slip("order"),))


def _speaks_to_many(slips: list[Slip], a: Alignment, task: _Task) -> bool:
    """yUyaM karizyaTa for tvaM karizyasi, where the exercise says no more than "you". Every "you" must have changed."""
    if any(s.kind != "number" or s.want.number != 1 or s.have.number != 3 for s in slips) or not any(s.typed == "yUyam" for s in slips):
        return False
    changed = {s.expected for s in slips}
    you = {w for w in a.expected if (r := words.readings(w)) and (r[0].features.person == 2 or r[0].entry_id == "yuzmad.pron")}
    return changed <= you <= changed and "(" not in task.exercise.prompt.en


def _rest(a: Alignment) -> Bi | None:
    return messages.REST_RIGHT if a.matched and len(a.expected) > 1 else None


def _turned(s: Slip) -> bool:
    """The verb stands in another voice or in another way of telling the past."""
    if s.kind in ("past", "shape", "voice"):
        return True
    return s.kind == "ending" and bool(s.want and s.have) and (s.want.voice or "active") != (s.have.voice or "active")


def _asks_that_it_be_done(s: Slip, a: Alignment) -> bool:
    """jalaM dIyatAm for jalaM yacCatu, where nobody is named who should give it."""
    asked = s.kind == "voice" and s.want.lakara == s.have.lakara == "lot" and s.have.voice == "passive"
    return asked and not any(w in _PRONOUNS or _only_nominative(w) for w in a.expected)


def _impersonal(slips: list[Slip], a: Alignment) -> bool:
    """tena gatam for saH gataH (3.4.72 with 3.4.70), where no object is in the way."""
    if len(slips) != 2 or any(s.want is None or s.have is None for s in slips):
        return False
    verb = next((s for s in slips if s.want.krt == s.have.krt == "ta"), None)
    doer = next((s for s in slips if s is not verb), None)
    if verb is None or doer is None:
        return False
    neuter = verb.have.gender == "n" and verb.have.number == 1 and verb.want.gender in (None, doer.want.gender)
    turned = doer.want.case == 1 and doer.have.case == 3 and doer.want.number == doer.have.number
    return neuter and turned and not _has_object(a.expected)


def _says_the_same(s: Slip, a: Alignment) -> bool:
    return _same_gerundive(s) or _same_time(s, a) or _in_tas(s)


def _same_time(s: Slip, a: Alignment) -> bool:
    """lrt serves for every future (3.3.13), lut for one that is not today's (3.3.15); a wish or request may stand in
    vidhilin as well as in lot (3.3.161 and 162)."""
    if s.want is None or s.have is None or s.entry_id not in {r.entry_id for r in words.readings(s.expected)}:
        return False
    f, g = s.want, s.have
    if (f.person, f.number, f.voice or "active", f.derived) != (g.person, g.number, g.voice or "active", g.derived):
        return False
    pair = (f.lakara, g.lakara)
    return pair in {("lut", "lrt"), ("lot", "vidhilin")} or pair == ("lrt", "lut") and "adya" not in a.expected


def _in_tas(s: Slip) -> bool:
    """vfkzataH for vfkzAt (5.4.45). Not with roots hA and ruh, which the rule leaves out: those are never frames of ours."""
    if s.want is None or s.want.case != 5 or not s.typed.endswith("taH"):
        return False
    stems = {e.nominal.stem for r in words.readings(s.expected) if (e := words.entry(r.entry_id)) and e.nominal}
    return s.typed[:-3] in stems and s.typed[-4] in "aiuf"


def _shortened(s: Slip, task: _Task) -> bool:
    """sundari asti: a long i, u or f at the end may be shortened before another vowel (6.1.127)."""
    if s.kind not in FORMS | {"length"} or s.expected[-1:] not in ("I", "U", "F") or s.typed != s.expected[:-1] + s.expected[-1].lower():
        return False
    for said in task.typed.readings:
        after = said.split()[said.split().index(s.typed) + 1 :] if s.typed in said.split() else []
        if after and after[0][0] in VOWELS and after[0][0].lower() != s.typed[-1]:
            return True
    return False


def _gender_open(s: Slip, a: Alignment, task: _Task) -> bool:
    """tAH for te, where nothing else in the sentence has a gender: "they" does not say."""
    if s.kind != "gender" or s.want is None or s.want.pos != "pron" or s.want.number == 1 or s.want.case != 1:
        return False
    if any(k.startswith(("pron.", "agree.")) for k in task.exercise.skills):
        return False
    others = [words.readings(w)[0].features for w in a.expected if w != s.expected and words.readings(w)]
    return not any(f.gender and f.case == 1 and f.number == s.want.number for f in others)


def _same_gerundive(s: Slip) -> bool:
    """khAditavyam, khAdanIyam, khAdyam"""
    return bool(s.kind == "shape" and s.want and s.have and s.want.krt in _GERUNDIVES and s.have.krt in _GERUNDIVES
                and (s.want.gender, s.want.case, s.want.number) == (s.have.gender, s.have.case, s.have.number))


def _as_meant(s: Slip, task: _Task, a: Alignment) -> Slip:
    """One form may be several: a neuter word looks the same as doer and as object, dve is feminine and neuter. The
    sentence says which is meant."""
    if s.want is None:
        return s
    if s.kind == "gender":
        return _gender_meant(s, a)
    if s.want.case != 1 or s.kind not in ("case", "vocative", "ending", "form"):
        return s
    if s.expected in _PRONOUNS or not any((r.entry_id, r.features) == (s.entry_id,
                                                                       s.want.model_copy(update={"case": 2})) for r in words.readings(s.expected)):
        return s
    asked = {k.split(".")[1] for k in task.exercise.skills if k.startswith("case.")}
    doers = [w for w in _all_words(task, a) if w != s.expected and (w in _PRONOUNS or _only_nominative(w))]
    if "1" not in asked and ("2" in asked or doers or any(k.startswith("govern.") for k in task.exercise.skills)):
        return replace(s, want=s.want.model_copy(update={"case": 2}))
    return s


def _gender_meant(s: Slip, a: Alignment) -> Slip:
    possible = {r.features.gender for r in words.readings(s.expected) if r.entry_id == s.entry_id and r.features.case == s.want.case}
    if len(possible) < 2:
        return s
    for w in a.expected:
        found = words.readings(w)
        if w != s.expected and found and found[0].features.pos == "n" and found[0].features.gender in possible and found[0].features.number == s.want.number:
            return replace(s, want=s.want.model_copy(update={"gender": found[0].features.gender}))
    return s


def _all_words(task: _Task, a: Alignment) -> list[str]:
    return [*task.before.split(), *a.expected, *task.after.split()]


def _only_nominative(word: str) -> bool:
    found = [r for r in words.readings(word) if r.entry_id == words.readings(word)[0].entry_id]
    cases = {r.features.case for r in found} - {8}
    return cases == {1}


# ------------------------------------------------------------------ small words that may stand or fall

_IS = {"as.v2", "BU.v1", "vft.v1"}
_PRONOUNS = {"aham": (1, 1), "AvAm": (1, 2), "vayam": (1, 3), "tvam": (2, 1), "yuvAm": (2, 2), "yUyam": (2, 3)}


def _seen_in_sentence(s: Slip, a: Alignment, task: _Task) -> Slip | None:
    """None when the difference is none: aham beside a verb in -Ami may be left out or added, and so may "is" beside
    a noun or participle that tells the same without it."""
    word = s.expected if s.kind == "missing" else s.typed if s.kind == "extra" else ""
    if word in _PRONOUNS and _finite(a.expected) == {_PRONOUNS[word]}:
        return None
    copula = _copula(word) if word else None
    if copula is None or s.kind not in ("missing", "extra"):
        return s
    if s.kind == "extra" and _finite(a.expected):
        return replace(s, kind="copula")
    if s.kind == "extra":                          # saH gataH asti: right when it fits the doer
        return None if _fits_doer(copula, a.expected) else replace(s, kind="number", expected=word,
                                                                   want=copula.model_copy(update={"number": _doer(a.expected)[1]}), have=copula)
    return None if len(_nominatives(a.expected)) > 1 and "word:as.v2" not in task.exercise.skills else s


def _nominatives(ours: tuple[str, ...]) -> list[Features]:
    return [r[0].features for w in ours if (r := words.readings(w)) and r[0].features.case == 1]


def _doer(ours: tuple[str, ...]) -> tuple[int, int]:
    """Person and number the verb should have."""
    for w in ours:
        if w in _PRONOUNS:
            return _PRONOUNS[w]
    found = _nominatives(ours)
    return 3, found[0].number if found else 1


def _fits_doer(verb: Features, ours: tuple[str, ...]) -> bool:
    return (verb.person, verb.number) == _doer(ours)


@lru_cache(maxsize=4096)
def _finite(ours: tuple[str, ...]) -> set[tuple[int, int]]:
    """Person and number of the finite verbs."""
    out = set()
    for w in ours:
        found = [r.features for r in words.readings(w)]
        if found and found[0].lakara:
            out.add((found[0].person, found[0].number))
    return out


def _copula(word: str) -> Features | None:
    return next((r.features for r in words.readings(word) if r.entry_id in _IS and r.features.lakara == "lat"), None)


# ------------------------------------------------------------------ right, though not ours

_SHORT = {"mA", "me", "nO", "naH", "tvA", "te", "vAm", "vaH", "enam", "enAm", "enat", "enena", "enayA", "enayoH"}      # never first in a sentence


def _another_right_form(a: Alignment, slips: list[Slip], task: _Task) -> Finding:
    past = [s for s in slips if s.kind == "past"]
    if any(s.typed in _SHORT and not task.before and s.typed in task.opens for s in slips):
        return Finding("close", messages.NOT_FIRST, tuple(slips))
    if short := next((s for s in slips if s.expected in _SHORT and s.typed not in _SHORT), None):
        return _full_for_short(short, a, task)
    if _says_the_same(slips[0], a):
        return Finding("other", messages.join(messages.RIGHT_TOO, messages.practise(slips[0].expected)), tuple(slips))
    if not past:
        return Finding("also", messages.join(messages.RIGHT_TOO, messages.explain(slips[0])), tuple(slips))
    if len(past) == 1:
        agrees = _past_agrees(past[0], a)
        if agrees:
            return Finding("other", messages.join(messages.RIGHT_TOO, messages.practise(past[0].expected)), tuple(slips))
        if agrees is False:
            return Finding("close", messages.join(_rest(a), messages.explain(past[0])), tuple(slips))
    return Finding("unsure", messages.UNLISTED, tuple(slips))


def _full_for_short(s: Slip, a: Alignment, task: _Task) -> Finding:
    """`me` is both mahyam and mama, and only one of them fits. Our other answers say which, if they have the full form."""
    entries = {r.entry_id for r in words.readings(s.expected)}
    full = {w for answer in task.listed for w in _words(answer)
            if w not in _SHORT and (found := words.readings(w)) and found[0].entry_id in entries}
    if s.typed in full:
        return Finding("also", messages.RIGHT_TOO, (s,))
    if not full:
        return Finding("unsure", messages.UNLISTED, (s,))
    slip = compare(sorted(full)[0], s.typed)
    return Finding("close", messages.join(_rest(a), messages.explain(slip)), (slip,))


def _past_agrees(s: Slip, a: Alignment) -> bool | None:
    """saH gataH, saH agacCat, saH gatavAn say the same of a doer in the nominative. mayA paWitam does not become
    mayA apaWat. None when the sentence does not tell."""
    want, have = s.want, s.have
    if want is None or have is None:
        return None
    if want.krt and have.lakara and _is_the_doer(s.expected, a):
        return False                               # gItA in "gItA kaTAM paWati" is a name
    if have.krt == "ta":                           # -ta tells of the doer only with verbs of going and the like (3.4.72)
        return False if _takes_object(s.entry_id) and _nominatives(a.expected) and _has_object(a.expected) else None
    if want.krt == "ta":
        doers = [r for w in a.expected if (r := words.readings(w)) and r[0].features.pos == "pron" and r[0].features.case == 3]
        if doers:
            return False
        if _instrumental(a.expected) or have.krt == "tavat" and have.gender != want.gender:
            return None
    pronouns = [w for w in a.expected if w in _PRONOUNS]
    if have.krt == "tavat":
        return True if want.krt and want.gender == have.gender or not want.krt and _gender_of_doer(a.expected) == have.gender else None
    return True if have.person == (_PRONOUNS[pronouns[0]][0] if pronouns else 3) else None


def _is_the_doer(word: str, a: Alignment) -> bool:
    """The sentence has another verb, and nobody else to do it."""
    others = tuple(w for w in a.expected if w != word)
    return any(person == 3 for person, _ in _finite(others)) and not _nominatives(others)


_LIKE_GOING = ("gam", "yA", "i", "Sliz", "SI", "sTA", "As", "vas", "jan", "ruh", "jF", "pat", "sf", "viS", "vraj", "cal", "car", "Ap",
               "tF")      # 3.4.72, with room to spare


def _takes_object(entry_id: str) -> bool:
    e = words.entry(entry_id)
    return bool(e and e.verb and e.verb.root not in _LIKE_GOING and any(f.role == "object" and 2 in f.cases for f in _frames(entry_id, "", None)))


def _has_object(ours: tuple[str, ...]) -> bool:
    return any(found[0].features.case == 2 for w in ours if (found := words.readings(w)))


def _instrumental(ours: tuple[str, ...]) -> bool:
    return any(found[0].features.case == 3 for w in ours if (found := words.readings(w)))


def _gender_of_doer(ours: tuple[str, ...]) -> str | None:
    found = {r[0].features.gender for w in ours if (r := words.readings(w)) and r[0].features.case == 1 and r[0].features.gender}
    return found.pop() if len(found) == 1 else None


def _case_allowed(s: Slip, a: Alignment) -> Finding | None:
    """grAmAya gacCati for grAmaM gacCati: both cases stand in one frame of the verb. Only when it is clear that the
    frame speaks of this word: one word that governs, one noun in that case."""
    want, have = s.want, s.have
    if want is None or have is None or want.case == 1:             # nothing takes the place of the nominative
        return None
    tops = {w: found[0] for w in a.expected if (found := words.readings(w))}
    if want.case == 3 and have.case == 6 and any(r.features.krt in _GERUNDIVES for r in tops.values()) and _can_act(s):
        owned = any(r.features.case == 1 and r.features.pos == "n" for r in tops.values())       # mama BojanaM KAditavyam: or "my food"?
        return Finding("unsure" if owned else "also", messages.join(messages.UNLISTED if owned else messages.RIGHT_TOO, messages.BY_OR_OF), (s,))
    if _is_nearness(want, have, s) and all(r.entry_id in _RESTING for r in tops.values() if r.features.lakara):
        return Finding("also", messages.join(messages.RIGHT_TOO, messages.NEARNESS), (s,))
    governors = [r for r in tops.values() if r.features.lakara or r.features.krt or r.features.pos == "ind"]
    nouns = [r for r in tops.values() if r.features.case == want.case and not r.features.krt]
    frames = [f for r in governors for f in _frames(r.entry_id, r.features.derived, r.features.voice)]
    both = [f for f in frames if want.case in f.cases and have.case in f.cases]
    owner = want.case == 6 and any(r.features.case and w != s.expected for w, r in tops.items())      # the genitive may belong to a noun
    one_place = len([f for f in frames if want.case in f.cases]) == 1 or both and both[0].role == "place" and _is_place(s.entry_id)
    alone = len(nouns) <= 1 and len(governors) == 1 and not owner and one_place
    if both and both[0].status == "rule":
        if alone:
            return Finding("also", messages.join(messages.RIGHT_TOO, messages.sentence(both[0].note)), (s,))
        return Finding("unsure", messages.UNLISTED, (s,))
    roles = {f.role for f in frames if want.case in f.cases}
    disputed = next((f for f in frames if have.case in f.cases and f.role in roles and f.status != "rule"), None)
    if disputed:
        return Finding("close", messages.join(messages.explain(s), messages.sentence(disputed.note)), (s,))
    return None


_GERUNDIVES = {"tavya", "aniya", "ya_gerundive"}
_RESTING = {"as.v2", "BU.v1", "vft.v1", "vas.v1", "sTA.v1", "vid.v4"}


def _can_act(s: Slip) -> bool:
    """mama kartavyam for mayA kartavyam (2.3.71): it is the doer who may stand in the genitive, not the pen he writes with."""
    if s.want.pos == "pron":
        return True
    noun = material().nouns.get(s.entry_id)
    return noun is not None and "person" in noun.groups


def _is_nearness(want: Features, have: Features, s: Slip) -> bool:
    """samIpam, samIpena, samIpAt, samIpe alike (2.3.35 and 2.3.36)."""
    e = words.entry(s.entry_id)
    near = bool(e and e.nominal and e.nominal.stem in ("samIpa", "antika", "nikawa", "dUra"))
    adverb = have.case in (2, 3, 5, 7) or have.case == 1 and have.gender == "n"      # samIpam looks the same as doer and as object
    return near and adverb and want.number == have.number == 1 and want.case in (2, 3, 5, 7)


def _is_place(entry_id: str | None) -> bool:
    noun = material().nouns.get(entry_id or "")
    return noun is not None and "place" in noun.groups


@lru_cache(maxsize=1024)
def _frames(entry_id: str, derived: str, voice: str | None) -> tuple:
    try:
        return tuple(library.frames(entry_id, derived=derived, voice="passive" if voice == "passive" else "active"))
    except Exception:                              # no frame is known: then nothing is excused, and nothing more is claimed
        return ()


# ------------------------------------------------------------------ words we did not ask for

_BROKEN = {"stem", "form", "halant"}               # no word at all, whatever stands around it


def _with_other_words(task: _Task, a: Alignment, slips: list[Slip], other: list[Slip]) -> Finding:
    s = other[0]
    others = [x for x in slips if x not in other and not _agrees_with(x, s)]
    broken = [x for x in others if x.kind in _BROKEN]
    if s.kind == "word" and task.exercise.kind in _ONE_WORD:      # a form of what is shown was asked for, not another word
        return Finding("wrong", messages.explain(s), (s,))
    if len(other) == 1 and s.kind == "word" and _exact_synonym(s):
        if others and s.want.pos == "ind" and all(x.kind == "missing" for x in others):      # cet for yadi ... tarhi
            return Finding("unsure", messages.UNLISTED, tuple(slips))
        if others:
            return Finding("close" if len(others) == 1 and others[0].small else "wrong",
                           messages.join(messages.REST_RIGHT, messages.explain_all(others)), tuple(others))
        asked = any(k.startswith("word:") and words.same_meaning(k[5:], s.entry_id) for k in task.exercise.skills)
        return Finding("other", messages.join(messages.RIGHT_TOO, messages.practise(s.expected)),
                       (s,)) if asked else Finding("also", messages.RIGHT_TOO, (s,))
    if len(other) == 1 and len(others) <= 1 and (a.matched or len(a.expected) == 1):
        if s.kind == "word":
            say = messages.other_word(s.typed, words.meaning(s.entry_id, "hi"), words.meaning(s.entry_id, "en"))
        else:
            say = messages.join(messages.explain(s), messages.UNLISTED)
        if others and _turned(others[0]):          # striyaH jalam Anayan for nArIBiH jalam AnItam
            return Finding("unsure", messages.UNLISTED, tuple(slips))
        if s.kind == "word" and others and others[0].kind == "missing":        # salakzmaRaH: one word for two of ours
            return Finding("unsure", say, tuple(slips))
        if others and not _governs(s.expected):    # the slip beside it stands whatever this word means
            return Finding("wrong", messages.join(messages.explain(others[0]), say), tuple(slips))
        return Finding("unsure", messages.join(messages.REST_RIGHT if a.matched and not others else None, say), tuple(slips))
    if not a.matched and all(x.kind == "unknown" for x in slips):
        return Finding("wrong", messages.NOTHING_KNOWN, tuple(slips))
    if len(broken) > 1:                            # ye puzpa sundara: whatever ye may be, these two need their endings
        return Finding("wrong", messages.explain_all(broken), tuple(slips))
    return Finding("unsure", messages.UNLISTED, tuple(slips))


def _agrees_with(x: Slip, other: Slip) -> bool:
    """paWitAH beside granTAH, where our sentence has paWitAni beside pustakAni: that is as it should be."""
    if x.kind not in ("gender", "ending") or x.have is None or other.have is None or x.want is None or other.want is None:
        return False
    f, g = x.have, other.have
    return (f.gender, f.number, f.case) == (g.gender, g.number, g.case) and (x.want.number, x.want.case) == (other.want.number, other.want.case)


def _exact_synonym(s: Slip) -> bool:
    from .slips import place
    ours = words.readings(s.expected)
    return bool(ours and s.want and s.have) and place(s.want) == place(s.have) and words.same_meaning(ours[0].entry_id, s.entry_id)


def _governs(word: str) -> bool:
    found = words.readings(word)
    return not found or bool(found[0].features.lakara or found[0].features.krt or found[0].features.pos == "ind")


def _ask_checker(found: Finding, given: str) -> Finding:
    """A sentence unlike ours: the checker can at least say whether its grammar holds."""
    result = _checked(given)
    if result is None or result.understood < 0.99 or read(given).plain:      # pata nahin: what is meant is not even certain
        return found
    if any(d.level == "error" and d.confidence >= 0.9 for d in result.diagnostics):
        return replace(found, verdict="wrong", say=result.summary)
    return replace(found, say=messages.join(found.say, messages.GRAMMAR_HOLDS)) if result.ok else found


# ------------------------------------------------------------------ into a Graded

def _graded(found: Finding, exercise: Exercise, given: str) -> Graded:
    good = found.verdict in _GOOD
    diagnostics = [_note(found.verdict, found.say, given)] if found.verdict in _CODE_OF else []
    if found.verdict != "right":
        diagnostics += [_diagnostic(s, given) for s in found.slips[:3]]
    ours = "" if found.verdict == "empty" else found.ours
    explain = exercise.explain if found.verdict in ("right", "also", "wrong", "close") else None
    return Graded(correct=good, close=found.verdict == "close", message=messages.join(found.say, explain),
                  expected=[sa(_shown(ours))] if ours else [], diagnostics=diagnostics)


def _shown(answer: str) -> str:
    return re.sub(r"\s*\.", ".", answer.replace("_", " ")).strip()


def _note(kind: str, say: Bi, given: str) -> Diagnostic:
    return Diagnostic(code=_CODE_OF[kind], level=_LEVELS[kind], start=0, end=len(given), title=say, hints=[], explain=say, rules=[], confidence=1.0)


def _diagnostic(slip: Slip, given: str) -> Diagnostic:
    start, end = _where(slip.typed, given)
    say = messages.explain(slip)
    level = "suggestion" if slip.kind in ("variant", "past") else "check" if slip.kind in ("word", "unknown", "extra") else "error"
    return Diagnostic(code=f"answer.{slip.kind}", level=level, start=start, end=end, title=say, hints=[], explain=say, rules=_rules(slip),
                      confidence=0.6 if level == "check" else 0.9)


def _where(typed: str, given: str) -> tuple[int, int]:
    """The place of a word in the text as written; the whole text when it cannot be told."""
    for m in re.finditer(r"\S+", given):
        if typed and typed.split()[0] in read(m[0]).readings:
            return m.start(), m.end()
    return 0, len(given)


_RULES = {"visarga": "script.visarga", "final-m": "script.anusvara", "halant": "script.halanta", "natva": "8.4.1", "avagraha": "script.avagraha",
          "space": "script.spaces",
          "augment": "tense.augment", "pada": "verb.pada", "copula": "be.copula", "person": "agree.verb-subject"}


def _rules(slip: Slip) -> list[RuleRef]:
    named = _RULES.get(slip.kind) or (f"case.{slip.want.case}" if slip.kind == "case" and slip.want else None)
    return [RuleRef(id=named)] if named else []

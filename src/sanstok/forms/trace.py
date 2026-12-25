"""Vidyut's record of a derivation, turned into the few steps a learner can follow.

Vidyut logs every rule it applies, most of them book-keeping. A learner needs "gam + ti, gam + a + ti, gacC + a + ti".
So we follow each piece from the step that brings it in, drop what changes nothing on paper, show the personal ending
and the doubled syllable in their finished shape from the start, and say each remaining rule in plain words.

The words are in rule_words.tsv, one row for each sutra. Its column `kind` says how a step is treated:

    mark, stem, sound, drop   shown as it is
    ending     shapes the personal ending: shown at the step that brings the ending in
    copy       shapes the doubled syllable: shown at the step that doubles the root
    optative   a run of these makes one step
    nasal      a run of these makes one step, in the words of the last
    final      changes the end of the finished word: shown at once in its last shape
    hide       book-keeping: its effect goes with the step before
    skip       book-keeping: its effect goes with the step after
"""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

from vidyut.prakriya import Prakriya

from ..contracts import Bi, DerivationStep, RuleRef, sa

TENSE_RULES = {"3.2.123": "lat", "3.2.111": "lan", "3.3.13": "lrt", "3.3.162": "lot", "3.3.161": "vidhilin", "3.2.115": "lit",
               "3.3.15": "lut", "3.2.110": "lun", "3.3.139": "lrn", "3.3.173": "ashirlin"}
ENDING = "3.4.78"
DOUBLING = ("6.1.8", "6.1.9", "6.1.10", "6.1.11")
_LIGHTER = ("7.4.59", "7.4.60", "7.4.61", "7.4.62", "7.4.66", "8.4.54")       # already told in the words for DOUBLING

JOINED = Bi(hi="सब टुकड़े मिलकर पूरा शब्द बन गए।", en="All the pieces join into the finished word.")


@dataclass(frozen=True)
class Words:
    kind: str
    say: Bi


@lru_cache(maxsize=1)
def _table() -> dict[str, Words]:
    with Path(__file__).with_name("rule_words.tsv").open(encoding="utf-8") as f:
        return {r["rule"]: Words(r["kind"], Bi(hi=r["hi"], en=r["en"])) for r in csv.DictReader(f, delimiter="\t")}


def words(rule: str) -> Words | None:
    return _table().get(rule)


@dataclass(frozen=True)
class Piece:
    """One building block: `rule` brought it in ("" for the root and its prefixes)."""
    key: int
    rule: str
    text: str


State = tuple[Piece, ...]


@dataclass(frozen=True)
class Event:
    rule: str                      # sutra number, "" where Vidyut names none
    state: State                   # after the step
    also: tuple[str, ...] = ()     # further rules told in the same step

    @property
    def kind(self) -> str:
        found = words(self.rule)
        if found:
            return found.kind
        return "hide" if self.rule.startswith(("1.", "0")) else ""     # rules about the grammar itself; Dhatupatha notes


def shown(state: State) -> str:
    return " + ".join(p.text for p in state if p.text)


# ------------------------------------------------------------------ reading the record

def _sutra(code: str) -> str:
    """"3.1.40:1" and "6.1.64.2" -> the number of the sutra they belong to."""
    found = re.match(r"\d+\.\d+(\.\d+)?", code)
    return found[0] if found else ""


def _follow(old: State, texts: list[str], rule: str, fresh: int) -> State:
    """Match the pieces of the next record to those before it. Right to left, so that of two equal pieces the first is
    the new one: it is the added syllable when a root is doubled."""
    extra, out, i = len(texts) - len(old), [], len(old) - 1
    for text in reversed(texts):
        if extra and (i < 0 or old[i].text != text):
            out.append(Piece(fresh + extra, rule, text))
            extra -= 1
        else:
            out.append(replace(old[i], text=text))
            i -= 1
    return tuple(reversed(out))


def _events(prakriya: Prakriya) -> tuple[State, list[Event]]:
    """The root with its prefixes, and every step after that, book-keeping already folded in."""
    state: State = ()
    start: State = ()
    out: list[Event] = []
    for n, step in enumerate(prakriya.history):
        rule = _sutra(step.code)
        state = _follow(state, [str(t) for t in step.result], "" if rule.startswith("1.") else rule, n * 10)
        if rule == "7.2.80" and state[-1].text == "Ana":       # two that Vidyut files under other numbers:
            rule = "7.2.82"                                    # the m of laBamAna
        elif rule == "1.3.3" and any(p.text == "iw" and p.key > n * 10 for p in state):
            rule = "7.2.73"                                    # the s and i of ayAsizuH
        event = Event(rule, state)
        if event.kind == "skip":
            continue
        if event.kind != "hide":
            out.append(event)
        elif out:
            out[-1] = replace(out[-1], state=state)
        else:
            start = state
    return start, [replace(e, state=_unmarked(e.state)) for e in out]


def _unmarked(state: State) -> State:
    """Without the accent and nasal marks of the Dhatupatha spelling; the t that 6.1.73 puts before C is c at once."""
    return tuple(replace(p, text=re.sub(r"[~\\^]", "", p.text).replace("tC", "cC")) for p in state)


# ------------------------------------------------------------------ making it short

def _put(event: Event, key: int, text: str) -> Event:
    return replace(event, state=tuple(replace(p, text=text) if p.key == key else p for p in event.state))


def _without_abstract_tense(events: list[Event]) -> list[Event]:
    """Panini first adds an abstract "l" and then puts the ending in its place. On paper there is nothing yet."""
    out, hidden = [], None
    for event in events:
        if event.rule in TENSE_RULES:
            hidden = event.state[-1].key
        elif hidden is not None and (event.rule == ENDING or event.rule == "3.2.124"):
            hidden = None
        out.append(_put(event, hidden, "") if hidden is not None else event)
    return out


def _finished_early(events: list[Event]) -> list[Event]:
    """Show the ending, and the doubled syllable, in their finished shape from the step that brings them in."""
    out = list(events)
    for i, event in enumerate(events):
        if event.kind == "ending":
            last = event.state[-1]
            start = next((n for n, e in enumerate(events) if e.rule == ENDING), None)
            if start is None:
                start = next(n for n, e in enumerate(events) if any(p.key == last.key for p in e.state))
            for n in range(start, i + 1):
                out[n] = _put(out[n], last.key, last.text)
    for start, event in enumerate(events):
        if event.rule in DOUBLING and start:
            _light_syllable(events, out, start)
    return out


def _light_syllable(events: list[Event], out: list[Event], start: int) -> None:
    known = {p.key for p in events[start - 1].state}
    key = next((p.key for p in events[start].state if p.key not in known), None)
    if key is None:
        return
    told = []
    for i in range(start + 1, len(events)):
        now, before = dict((p.key, p.text) for p in events[i].state), dict((p.key, p.text) for p in events[i - 1].state)
        if [k for k in now if now[k] != before.get(k)] != [key] or not now[key]:
            continue
        for n in range(start, i + 1):
            out[n] = _put(out[n], key, now[key])
        if events[i].kind == "copy" and events[i].rule not in _LIGHTER:
            told.append(events[i].rule)
    out[start] = replace(out[start], also=tuple(dict.fromkeys(told)))


def _final_sound(events: list[Event], text: str) -> list[Event]:
    """t -> d -> t and s -> r -> H at the end of the word: go straight to the last."""
    out: list[Event] = []
    at_end = False
    for event in events:
        last, before = _tail(event.state), _tail(out[-1].state) if out else None
        if event.kind == "final" and before and last.text != before.text:
            at_end = True
            event = _put(event, last.key, before.text[:-1] + text[-1])
        elif at_end:
            event = _put(event, last.key, re.sub(r"(ru|.)$", text[-1], last.text))
        out.append(event)
    return out


def _tail(state: State) -> Piece | None:
    return next((p for p in reversed(state) if p.text), None)


def _runs_joined(events: list[Event]) -> list[Event]:
    """One step for a rule that applies twice, and for a run of rules that shape the same thing, in the words of the
    first (optative) or last (nasal)."""
    out: list[Event] = []
    for event in events:
        if out and (event.rule == out[-1].rule or event.kind in ("optative", "nasal") and out[-1].kind == event.kind):
            out[-1] = replace(event, rule=out[-1].rule if event.kind == "optative" else event.rule)
        else:
            out.append(event)
    return out


def _worth_showing(start: State, events: list[Event]) -> list[Event]:
    """Without the steps that change nothing on paper (the tense is told all the same), and without a sound that comes
    in only to drop again at the next step: the -s- of aBUt."""
    out: list[Event] = []
    seen = [shown(start)]
    for event in events:
        now = shown(event.state)
        if event.rule in TENSE_RULES:
            out.append(event)
            seen.append(seen[-1])
        elif event.kind in ("drop", "optative") and len(seen) > 1 and now == seen[-2] != seen[-1]:
            out.pop()
            seen.pop()
        elif now != seen[-1]:
            out.append(event)
            seen.append(now)
    return out


@dataclass(frozen=True)
class Trace:
    start: State
    events: tuple[Event, ...]

    @property
    def pieces(self) -> list[Piece]:
        """Every building block as it first appears, in the order of the word."""
        first: dict[int, Piece] = {p.key: p for p in self.start if p.text}
        for event in self.events:
            for p in event.state:
                if p.text:
                    first.setdefault(p.key, p)
        order = [p.key for p in (self.events[-1].state if self.events else self.start)]
        return [first[k] for k in order if k in first]


def trace(prakriya: Prakriya) -> Trace:
    """What happened on the way from the root to `prakriya.text`."""
    start, events = _events(prakriya)
    events = _runs_joined(_finished_early(_final_sound(_without_abstract_tense(events), prakriya.text)))
    return Trace(_unmarked(start), tuple(_worth_showing(start, events)))


# ------------------------------------------------------------------ saying it

def _change(before: str, after: str) -> Bi:
    """For the rare rules that nobody has put in words yet: say what can be seen."""
    old, new = before.split(" + "), after.split(" + ")
    gone, come = [p for p in old if p not in new], [p for p in new if p not in old]
    if gone and come:
        a, b = sa(" + ".join(gone)), sa(" + ".join(come))
        return Bi(hi=f"यहाँ “{a.deva}” बदलकर “{b.deva}” हो गया।", en=f"Here “{a.iast}” turns into “{b.iast}”.")
    if come:
        b = sa(" + ".join(come))
        return Bi(hi=f"यहाँ “{b.deva}” जुड़ता है।", en=f"Here “{b.iast}” is added.")
    if gone:
        a = sa(" + ".join(gone))
        return Bi(hi=f"यहाँ “{a.deva}” हट जाता है।", en=f"Here “{a.iast}” drops out.")
    return Bi(hi="यहाँ रूप थोड़ा बदलता है।", en="Here the form changes a little.")


def steps(found: Trace, special: dict[str, Bi]) -> list[DerivationStep]:
    """The steps in words. `special` gives the words that depend on the form: the tense, the person. Without words for
    the tense, as in a participle, that step is left out."""
    out, before = [], shown(found.start)
    for event in found.events:
        if event.rule in TENSE_RULES and event.rule not in special:
            continue
        after = before if event.rule in TENSE_RULES else shown(event.state)
        text = special.get(event.rule) or (w.say if (w := words(event.rule)) else _change(before, after))
        for more in _sayings(event.also):
            text = Bi(hi=f"{text.hi} {more.hi}", en=f"{text.en} {more.en}")
        out.append(DerivationStep(rule=RuleRef(id=event.rule) if event.rule else None, before=sa(before), after=sa(after), say=text))
        before = after
    return out


def _sayings(rules: Iterable[str]) -> list[Bi]:
    return [w.say for r in rules if (w := words(r))]

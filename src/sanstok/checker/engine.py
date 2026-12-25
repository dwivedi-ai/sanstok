"""Turns the findings of all checks into diagnostics.

Every correction is tried out: the changed sentence is read and checked again, and a correction that brings a new error, or
does not remove what it is for, is not offered. That also keeps one mistake from being reported many times: findings that
vanish with the best correction of a graver one are its echoes and are dropped.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from functools import lru_cache

from .. import library, reader
from ..contracts import Bi, Diagnostic, Edit, Fix, RuleRef
from ..corpus.metre import scanning
from ..text import to_slp1
from . import agreement, clauses, describing, everyday, genders, government, hindi, joins, known, roles, script, wordforms
from .finding import Finding, apply, edits_for, written
from .words import S, as_written, readings, sentences, with_every_reading, with_participles

_CHECKS = (script, wordforms, joins, clauses, agreement, describing, government, everyday, genders, hindi)
_RANK = {"error": 0, "check": 1, "unknown": 2, "suggestion": 3}
_SURE = 0.95                                                 # an error without a tested correction must be this certain
_MOST_FIXES = 3
_LOST_VISARGA = Bi(hi="यह तभी ठीक है जब किसी शब्द के अंत का विसर्ग सन्धि से हट गया हो।", en="It is right only if a visarga has dropped from the end of a word by sandhi.")
# Faults seen only from how the whole sentence hangs together. In a long or many-verbed sentence the program may have put the
# words together wrongly, so there it asks instead of judging.
_BY_STRUCTURE = ("agree.person", "agree.number", "agree.bhavat", "agree.participle", "voice.", "case.object", "case.verb-frame")
_SHORT = 10
_SANDHI_TAIL = 2                                             # letters that sandhi may change at the end of a word: tAMS (ca) for tAn
_PHRASE = 5                                                  # so many words can be taken in without a verb
_BY_VERB = ("agree.", "case.", "voice.", "clause.", "tense.")

Tally = Counter[tuple[str, str]]                             # (level, code) -> how often


def findings(s: S) -> list[Finding]:
    out = _findings(s)
    if known.is_known(to_slp1(s.typed(), s.script)):
        return [f for f in out if f.code.startswith("script.")]
    if any(f.level in ("error", "check") and f.code.startswith(_BY_VERB) for f in out):
        others = [_findings(x) for x in with_participles(s)]
        best = min(others, key=lambda fs: sum(f.level in ("error", "check") for f in fs), default=None)
        if best is not None and not any(f.level in ("error", "check") for f in best):
            return best
        if others:
            for f in out:
                f.level = "check" if f.level == "error" and f.code.startswith(_BY_VERB) else f.level
    return out


def _findings(s: S) -> list[Finding]:
    out = _found(s)
    _doubt(s, out)
    if any(w.hidden for w in s.words) and _without_sandhi(s):
        known = {(f.code, f.at) for f in out}
        for f in _found(as_written(s)):                      # bAlikA hasan avadat: right only if bAlikAH was meant
            if (f.code, f.at) not in known:
                f.level = "check" if f.level == "error" else f.level
                f.confidence = min(f.confidence, 0.85)
                f.explain = Bi(hi=f"{f.explain.hi} {_LOST_VISARGA.hi}", en=f"{f.explain.en} {_LOST_VISARGA.en}")
                out.append(f)
    out.sort(key=lambda f: (_RANK[f.level], -f.weight, -f.confidence, f.at))
    seen: set[tuple[str, int]] = set()
    return [f for f in out if not ((f.code, f.at) in seen or seen.add((f.code, f.at)))]


def _doubt(s: S, out: list[Finding]) -> None:
    """An error must hold for every reading the grammar allows, and for words that the writer set apart: where the program
    had to cut words out of a joined text, it may have cut them wrongly."""
    if not any(f.level == "error" for f in out):
        return
    if _is_verse(s):                                         # a poet may do more than a writer of prose: word order, "so" for "sa" (6.1.134)
        for f in out:
            if f.level == "error" and not f.code.startswith(("form.", "script.")):
                f.level, f.confidence = "check", min(f.confidence, 0.8)
    for f in out:
        if f.level == "error" and f.code.startswith("sandhi.") and not _apart(s, f.at):
            f.level, f.confidence = "check", min(f.confidence, 0.8)              # sotkAm is sA + utkAm, not saH + tkAm
    errors = [f for f in out if f.level == "error" and not f.code.startswith(("sandhi.", "script."))]
    if not errors:
        return
    every = with_every_reading(s)
    still = {(f.code, f.at) for f in _found(every)}
    for f in errors:
        w = s.words[f.at]
        verb_too = w.is_nominal and any(r.finite for r in every.words[f.at].rs)      # SyAmaH: "dark", but also "we sharpen"
        if (f.code, f.at) not in still or verb_too or not all(_apart(s, i) for i in (f.at, *f.related)) or _literary(s, f):
            f.level, f.confidence = "check", min(f.confidence, 0.8)


def _literary(s: S, f: Finding) -> bool:
    """Texts leave out verbs and let clauses run into each other. There the program can join two words that have nothing to
    do with each other: gocare yasya muzyeta, tena cOrAH ..."""
    if not f.code.startswith(("agree.", "voice.", "case.")):
        return False
    if s.has("iti") and f.code.startswith("agree."):
        return True                                          # vyAmUQAH saH iti: whose words are they?
    first = next(c for c in s.clauses if any(w.i == f.at for w in c)).words[0]
    if first.i == f.at > 0 and not s.words[f.at - 1].breaks and f.code.startswith("agree."):
        return True                                          # Bavet prItaH sOhfdaM nAsti: it may end the clause before
    verbs = [w.i for w in s.words if w.is_finite]
    if not verbs:
        named = sum(w.noun and w.only(1) for w in s.words)   # SOcam anAyAsaH maNgalaM priyavAditA: a list
        return named > 2 or len(s.words) > _PHRASE and not _near(f, 3) or len(s.words) > _PHRASE + 2
    ends = (f.at, *f.related[:1])
    crossed = any(min(ends) < v < max(ends) for v in verbs) or f.at in verbs and max(ends) > f.at
    return crossed and len(s.words) > _PHRASE - 1


def _apart(s: S, i: int) -> bool:
    """A word of its own, and all of it was read: not anATAH for anATAsmy, where asmi is lost."""
    w = s.words[i]
    typed = to_slp1(w.surface, s.script)
    same = next((k for k, (a, b) in enumerate(zip(typed, w.text, strict=False)) if a != b), min(len(typed), len(w.text)))
    return len(typed) - same <= _SANDHI_TAIL and (i == 0 or s.words[i - 1].end < w.start) and (i + 1 == len(s.words) or w.end < s.words[i + 1].start)


def _one_word_after_all(s: S, i: int) -> bool:
    """AsIdasi, "you sit down", was read as AsIt + asi."""
    w = s.words[i]
    a = max((x.start for x in s.words[: i + 1] if x.start == s.words[0].start or s.text[x.start - 1].isspace()), default=w.start)
    end = next((k for k in range(w.end, s.end) if s.text[k].isspace()), s.end)
    whole = s.text[a:end].strip()
    return whole != w.surface and any(r.finite and r.source == "forms" for r in readings(to_slp1(whole)))


def _without_sandhi(s: S) -> bool:
    """Every word stands as it would alone, so the writer does not join words."""
    return all(w.surface == written((w.text,), after.text, s.script) or w.surface == written((w.text,), "", s.script) for w, after in zip(s.words, s.words[1:], strict=False))


def _found(s: S) -> list[Finding]:
    out = [f for check in _CHECKS for f in check.check(s)]
    for f in out:
        if f.level == "error" and f.code.startswith(_BY_STRUCTURE) and (not s.simple and not _near(f) or len(s.words) > _SHORT and not _near(f, 1)):
            f.level = "check"
    out = [f for f in out if not f.code.startswith("agree.") or f.code == "agree.noun-gender" or (s.simple or _near(f)) and (_apart(s, f.at) or not _one_word_after_all(s, f.at))]
    if not any(f.level != "suggestion" for f in out) and not _is_verse(s):
        out += [f for f in roles.check(s, joined=not _without_sandhi(s)) if all(_apart(s, i) for i in (f.at, *f.related))]
    return out


def _is_verse(s: S) -> bool:
    return scanning([to_slp1(s.typed(), s.script)])[0]


def _near(f: Finding, within: int = 4) -> bool:
    return all(abs(i - f.at) <= within for i in f.related)


def judge(s: S) -> list[Diagnostic]:
    """The diagnostics of one sentence, in the order of the text."""
    left = findings(s)
    before = Counter((f.level, f.code) for f in left)
    out = []
    while left:
        f = left.pop(0)
        fixes, after = _tested(s, f, before)
        if f.level == "error" and not fixes and f.confidence < _SURE:
            f.level = "check"
        out.append(diagnostic(s, f, fixes))
        if after is not None:
            left = _not_explained(left, after)
    return sorted(out, key=lambda d: (d.start, _RANK[d.level]))


def _tested(s: S, f: Finding, before: Tally) -> tuple[list[Fix], Tally | None]:
    """The corrections that hold, and what is left to complain about after the first."""
    offered = [(label, edits) for label, edits in f.edits] + [(r.label, edits_for(s, r)) for r in f.repairs]
    fixes: list[Fix] = []
    first: Tally | None = None
    for label, edits in offered:
        if len(fixes) == _MOST_FIXES:
            break
        inside = [Edit(start=e.start - s.start, end=e.end - s.start, text=e.text) for e in edits]
        result = apply(s.typed(), inside)
        if any(x.result == result for x in fixes) or result == s.typed():
            continue
        after = tally(result, s.script)
        if holds(f, before, after):
            fixes.append(Fix(label=label, edits=edits, result=result.strip()))
            first = first if first is not None else after
    return fixes, first


def holds(f: Finding, before: Tally, after: Tally) -> bool:
    mine = f.level, f.code
    if after[mine] >= before[mine]:
        return False
    new_errors = +Counter({k: n - before[k] for k, n in after.items() if k[0] == "error"})
    if new_errors:
        return False
    if f.level in ("error", "check"):
        new_words = sum(n for k, n in after.items() if k[0] == "unknown") > sum(n for k, n in before.items() if k[0] == "unknown")
        return not new_words and _weight(after) < _weight(before)
    return True


def _weight(t: Tally) -> int:
    return sum(n * {"error": 100, "check": 1}.get(level, 0) for (level, _), n in t.items())


def _not_explained(left: list[Finding], after: Tally) -> list[Finding]:
    """Findings that are still there once the first one is corrected."""
    remaining = Counter(after)
    out = []
    for f in left:
        if remaining[f.level, f.code] > 0:
            remaining[f.level, f.code] -= 1
            out.append(f)
    return out


@lru_cache(maxsize=4_000)
def tally(sentence: str, script_name: str) -> Tally:
    """How many findings of each kind a sentence has."""
    return Counter((f.level, f.code) for s in sentences(reader.read(sentence, script_name)) for f in findings(s))


def diagnostic(s: S, f: Finding, fixes: list[Fix]) -> Diagnostic:
    w = s.words[f.at]
    start, end = f.span or (w.start, w.end)
    return Diagnostic(
        code=f.code, level=f.level, start=start, end=end, related=[(s.words[i].start, s.words[i].end) for i in f.related], title=f.title,
        hints=[h for h in f.hints if h.hi], explain=f.explain, rules=[RuleRef(id=i) for i in dict.fromkeys(f.rules) if library.rule(i)],
        fixes=fixes, example=f.example or _example(f.rules), confidence=f.confidence)


def _example(rules: tuple[str, ...]):
    """A right sentence from the rule card."""
    for i in rules:
        card = library.rule(i)
        if card and card.examples:
            return card.examples[0]
    return None


def summary(found: list[Diagnostic], words: int, unknown: int) -> Bi:
    """One or two plain sentences. It never says that a text is right beyond what was looked at."""
    if not words:
        return Bi(hi="अभी जाँचने के लिए कुछ नहीं है।", en="There is nothing to check yet.")
    n = Counter(d.level for d in found)
    hi, en = [], []
    if n["error"]:
        hi.append(f"{n['error']} जगह गलती है।")
        en.append(f"{n['error']} mistake{'s' if n['error'] > 1 else ''}.")
    else:
        hi.append("कोई गलती नहीं मिली।")
        en.append("No mistakes found.")
    if n["check"]:
        hi.append(f"{n['check']} जगह एक बार देख लीजिए।")
        en.append(f"{n['check']} place{'s' if n['check'] > 1 else ''} to look at again.")
    if unknown:
        hi.append(f"{unknown} शब्द मैं नहीं पहचान सका, इसलिए उनके बारे में कुछ नहीं कह सकता।" if unknown > 1 else "एक शब्द मैं नहीं पहचान सका, इसलिए उसके बारे में कुछ नहीं कह सकता।")
        en.append(f"I did not recognise {unknown} words, so I cannot judge them." if unknown > 1 else "I did not recognise one word, so I cannot judge it.")
    return Bi(hi=" ".join(hi), en=" ".join(en))


def judged(ss: list[S]) -> Iterator[Diagnostic]:
    for s in ss:
        yield from judge(s)

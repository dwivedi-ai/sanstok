"""Is this Sanskrit right? If not: where, why, and what would be right.

The one law: correct Sanskrit is never called wrong. `error` means that no permitted reading of the words makes the sentence
right and that the rule is undisputed; everything less certain is a `check`, and a word nobody knows is `unknown`.
A text is checked paragraph by paragraph, and what was checked once is remembered, so that a long text stays quick to edit.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from functools import lru_cache

from .. import reader
from ..contracts import CheckResult, Diagnostic, Edit, Fix, Reading, Score
from ..text import detect
from . import engine, style as advice
from .score import score
from .words import S, sentences

# A paragraph ends at an empty line, or at a line that closes with a mark; other line breaks may stand inside a verse.
_BORDER = re.compile(r"\n[ \t]*\n\s*|(?<=[।॥|.?!])[ \t]*\n\s*")


def check(text: str, style: str = "lasting", level: int | None = None) -> CheckResult:
    """Check a text. `style` is the sandhi style that advice follows; `level` is the learner's, and beginners get less advice."""
    done = list(parts(text, style, level))
    if len(done) == 1 and done[0].reading.text == text:
        return done[0]
    return _together(text, done)


def parts(text: str, style: str = "lasting", level: int | None = None) -> Iterator[CheckResult]:
    """The same, one paragraph at a time as they are finished. Places count from the start of the whole text."""
    script = detect(text)
    for start, end in _paragraphs(text):
        yield _shifted(_paragraph(text[start:end], script, style, level), start)


def _paragraphs(text: str) -> Iterator[tuple[int, int]]:
    start = 0
    for border in _BORDER.finditer(text):
        if text[start : border.start()].strip():
            yield start, border.end()
            start = border.end()
    if start < len(text) or not text:
        yield start, len(text)


@lru_cache(maxsize=500)
def _paragraph(text: str, script: str, style: str, level: int | None) -> CheckResult:
    reading = reader.read(text, script)
    ss = sentences(reading)
    found = list(engine.judged(ss))
    if not any(d.level == "error" for d in found):           # first the grammar, then the style
        found += [engine.diagnostic(s, f, _as_is(s, f)) for s, f in advice.check(ss, style, level)]
    return _result(reading, ss, found)


def _as_is(s: S, f) -> list[Fix]:
    """The edits of a piece of advice, which only join words by rule and need no trial."""
    return [Fix(label=label, edits=edits, result=engine.apply(s.text, edits)[s.start :][: len(s.typed()) + sum(len(e.text) - (e.end - e.start) for e in edits)].strip()) for label, edits in f.edits]


def _result(reading: Reading, ss: list[S], found: list[Diagnostic]) -> CheckResult:
    words = [w for s in ss for w in s.words if w.kind == "word"]
    unknown = sum(not w.known for w in words)
    return CheckResult(
        reading=reading, diagnostics=found, ok=not any(d.level == "error" for d in found), understood=round(1 - unknown / len(words), 3) if words else 1.0,
        summary=engine.summary(found, len(words), unknown), score=score(ss, found))


def _shifted(result: CheckResult, by: int) -> CheckResult:
    """The result as part of a longer text."""
    if not by:
        return result
    r = result.reading
    return result.model_copy(update={
        "reading": r.model_copy(update={
            "tokens": [t.model_copy(update={"start": t.start + by, "end": t.end + by}) for t in r.tokens],
            "sentences": [s.model_copy(update={
                "start": s.start + by, "end": s.end + by, "words": [_moved(w, by) for w in s.words], "alternatives": [[_moved(w, by) for w in way] for way in s.alternatives],
            }) for s in r.sentences]}),
        "diagnostics": [d.model_copy(update={
            "start": d.start + by, "end": d.end + by, "related": [(a + by, b + by) for a, b in d.related],
            "fixes": [f.model_copy(update={"edits": [Edit(start=e.start + by, end=e.end + by, text=e.text) for e in f.edits]}) for f in d.fixes],
        }) for d in result.diagnostics]})


def _moved(w, by: int):
    return w.model_copy(update={"start": w.start + by, "end": w.end + by})


def _together(text: str, done: list[CheckResult]) -> CheckResult:
    reading = Reading(text=text, script=done[0].reading.script if done else detect(text), tokens=[t for r in done for t in r.reading.tokens], sentences=[s for r in done for s in r.reading.sentences])
    found = [d for r in done for d in r.diagnostics]
    words = sum(r.score.words for r in done)
    unknown = round(sum((1 - r.understood) * r.score.words for r in done))
    clauses = sum(r.score.clauses for r in done)
    lemmas = {w.analyses[w.chosen].lemma.slp1 if w.analyses else w.text.slp1 for s in reading.sentences for w in s.words}
    ranges = [r.score.range for r in done]
    return CheckResult(
        reading=reading, diagnostics=found, ok=all(r.ok for r in done), understood=round(1 - unknown / words, 3) if words else 1.0, summary=engine.summary(found, words, unknown),
        score=Score(words=words, clauses=clauses, accuracy=round(sum(r.score.accuracy * r.score.clauses for r in done) / clauses, 3) if clauses else 0.0,
                    distinct_words=len(lemmas), range={k: max((r.get(k, 0) for r in ranges), default=0) for k in (ranges[0] if ranges else {})}))


__all__ = ["check", "parts"]

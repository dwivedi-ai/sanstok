"""The numbers a writer follows. Notes "Writing powerful Sanskrit" 03, section on measuring progress.

Each clause gets a mark: 1.00 correct, 0.80 a small error with the meaning clear, 0.50 a serious one, 0.10 meaning mostly
lost; accuracy is the mean. Only an `error` lowers a mark, since a `check` is a question. Words are counted after sandhi is
split. Which errors are small is this program's own division: those of sound, spelling, ending and place leave the meaning
clear, those of person, case and voice change who does what to whom.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from ..contracts import Diagnostic, Score
from .words import Clause, S, W

_SMALL = ("sandhi.", "script.", "form.", "order.", "agree.number", "agree.bhavat", "agree.adj-noun", "agree.participle", "agree.numeral", "tense.", "neg.ma-augment", "hindi.extra-is")


def score(sentences: list[S], found: list[Diagnostic]) -> Score:
    errors = [d for d in found if d.level == "error"]
    clauses = [c for s in sentences for c in s.clauses if any(w.kind == "word" for w in c)]
    marks = [_mark(c, errors) for c in clauses]
    words = [w for s in sentences for w in s.words if w.kind == "word"]
    return Score(
        words=len(words), clauses=len(clauses), accuracy=round(sum(marks) / len(marks), 3) if marks else 0.0,
        distinct_words=len({w.lemma or w.text for w in words}), range=_range(words))


def _mark(c: Clause, errors: list[Diagnostic]) -> float:
    start, end = c.words[0].start, c.words[-1].end
    here = [d for d in errors if start <= d.start < end]
    if not here:
        return 1.0
    serious = sum(not d.code.startswith(_SMALL) for d in here)
    if serious > 1 or len(here) > 3:
        return 0.1
    return 0.5 if serious or len(here) > 1 else 0.8


def _range(words: Iterable[W]) -> dict[str, int]:
    """How many different things of each kind occur."""
    kinds: dict[str, set[object]] = {k: set() for k in ("cases", "tenses", "participles", "persons", "voices", "derived_verbs")}
    compounds = Counter()
    for w in words:
        r = w.top
        if r is None:
            continue
        if r.case:
            kinds["cases"].add(r.case)
        if r.lakara:
            kinds["tenses"].add(r.lakara)
            kinds["persons"].add((r.person, r.number))
            kinds["voices"].add(r.voice)
        if r.krt:
            kinds["participles"].add(r.krt)
        if r.derived:
            kinds["derived_verbs"].add(r.derived)
        compounds["compounds"] += bool(r.members)
    return {k: len(v) for k, v in kinds.items()} | {"compounds": compounds["compounds"]}

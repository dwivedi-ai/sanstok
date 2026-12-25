"""Which gender of a noun comes first, and which one a source lists that hardly anybody uses.

The sources print "mn" without a word on which is usual, and the table a learner opens is that of the first gender. The tagged
words of the corpus decide. Only words that stand alone are counted: at the end of a compound a noun takes the gender of the
person it describes (padmalocanaH), so that locana would look masculine.
"""

from __future__ import annotations

import logging
from collections import Counter, defaultdict
from collections.abc import Iterable
from pathlib import Path

from . import keys
from .merge import Word
from .sources import vaidya

log = logging.getLogger(__name__)
Counts = dict[str, Counter[str]]               # number in the DCS word list -> uses by gender
ENOUGH = 8                                     # uses in the classical texts; below that all texts are asked
SURE, SHARE, FEW = 20, 0.03, 5                 # with this many uses, a gender with a smaller share and fewer uses goes


def counts() -> tuple[Counts, Counts]:
    """Uses in the classical texts, and in all. Both empty while the corpus is not built."""
    classical: Counts = defaultdict(Counter)
    everywhere: Counts = defaultdict(Counter)
    try:
        from ..corpus import store
        db, tags = store.connection(), store.tags()
        lines = {i for i, in db.execute("SELECT line.id FROM line JOIN chapter ON chapter.id = line.chapter JOIN work ON work.id = chapter.work "
                                        "WHERE work.classical = 1")}
        tokens = db.execute("SELECT line, lemma, feats FROM token ORDER BY line, i")
    except Exception as error:                      # its data are not built
        log.warning("no corpus, the genders stay in the order of the sources: %r", error)
        return {}, {}
    gender = {i: f.gender for i, (member, f) in tags.items() if not member and f.gender and f.pos != "v"}
    inside = {i for i, (member, _) in tags.items() if member}
    last, joined = None, False
    for line, lemma, tag in tokens:
        joined = joined and line == last
        if tag in gender and not joined:
            everywhere[str(lemma)][gender[tag]] += 1
            if line in lines:
                classical[str(lemma)][gender[tag]] += 1
        last, joined = line, tag in inside
    return classical, everywhere


def _uses(word: Word, table: Counts) -> Counter[str]:
    out: Counter[str] = Counter()
    for r in word.rows:
        if r.src == "dcs":
            out.update(table.get(r.ref, {}))
    return out


def order(words: Iterable[Word], printed_together: dict[str, set[str]]) -> dict[str, int]:
    """The usual gender first. A rare one goes, unless `printed_together` has it: genders that Vaidya gives one meaning ("m.n.").
    Our own glosses say what they mean and stay as they are."""
    classical, everywhere = counts()
    done = Counter()
    for w in words:
        if w.pos not in ("n", "name") or w.core is not None or len(w.genders) < 2:
            continue
        seen = _uses(w, classical)
        if seen.total() < ENOUGH:
            seen = _uses(w, everywhere)
        if (total := seen.total()) < ENOUGH:
            continue
        usual = sorted(w.genders, key=lambda g: -seen[g])
        both = printed_together.get(keys.fold(w.lemma), set())
        kept = [g for g in usual if total < SURE or seen[g] >= FEW or seen[g] >= SHARE * total or g in both]
        done["reordered"] += usual != w.genders
        done["dropped"] += len(kept) < len(usual)
        w.genders = kept
        if "f" not in kept:
            w.feminine = ""
    return dict(done)


def together(path: Path) -> dict[str, set[str]]:
    """Genders that Vaidya prints side by side for a word."""
    out: dict[str, set[str]] = defaultdict(set)
    if path.exists():
        for row in vaidya.rows(path):
            if not row.verb and len(row.genders) > 1:
                out[keys.fold(row.lemma)] |= set(row.genders)
    return out

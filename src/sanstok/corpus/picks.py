"""Chooses example sentences ahead of time: for each word and each grammatical form, the few lines that read best.

A beginner reads these, so a line scores by who wrote it, how short it is, how common its other words are, and
whether it is a whole sentence. Nothing is thrown out for being hard: a rare word may have only a hard line.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from itertools import groupby
from math import log10
from operator import itemgetter

from .gold import mark_feats

KEEP = 5                                           # lines per word and form
_TIER = {3: 34, 2: 24, 1: 10, 0: 0}
_PERIOD = {"vedic": -30, "early": 0, "classical": 2, "medieval": 0, "late": -4}
# Lines about sex, abuse or cut-off heads are pushed down, not hidden: they come up only when a word has nothing else.
_NOT_FIRST = frozenset(
    "mETuna surata stana jaGana yoni liNga veSyA kuwwanI jAra jAriRI rata ratI SiSna Baga puMScalI purIza vizWA mUtra "
    "Sukra vIrya caRqAla SUdra dAsI nitamba kuca cumb".split()
)


def choose(db: sqlite3.Connection) -> None:
    mark_feats(db)
    db.execute("CREATE TEMP TABLE quality(line INTEGER PRIMARY KEY, q INTEGER)")
    writer = db.cursor()
    writer.executemany("INSERT INTO quality VALUES(?,?)", _scores(db))
    db.executescript(f"""
        CREATE TABLE example(lemma INTEGER, feats INTEGER, place INTEGER, line INTEGER, q INTEGER,
                             PRIMARY KEY(lemma, feats, place)) WITHOUT ROWID;
        INSERT INTO example SELECT lemma, feats, place, line, q FROM (
          SELECT lemma, feats, line, q, row_number() OVER (PARTITION BY lemma, feats ORDER BY q DESC, line) AS place FROM (
            SELECT token.lemma, token.feats, token.line, max(q + 3 * (free.n = 1)) AS q
            FROM quality JOIN token USING (line)
                 JOIN (SELECT line, start, count(*) AS n FROM token GROUP BY 1, 2) AS free
                   ON free.line = token.line AND free.start = token.start
            WHERE token.flags & 1 GROUP BY 1, 2, 3
          )
        ) WHERE place <= {KEEP} ORDER BY lemma, feats, place;
    """)


def _scores(db: sqlite3.Connection) -> Iterator[tuple[int, int]]:
    rows = db.execute("""
        SELECT line.id, line.is_verse, line.verse, line.part, work.tier, work.period, work.author <> '', line.chapter,
               line.text LIKE '''%', token.flags, feats.member, mark.predicate, mark.finite, lemma.slp1, total.classical_rank
        FROM line JOIN chapter ON chapter.id = line.chapter JOIN work ON work.id = chapter.work
             JOIN token ON token.line = line.id JOIN feats ON feats.id = token.feats JOIN mark ON mark.feats = token.feats
             JOIN lemma ON lemma.id = token.lemma JOIN total ON total.key = lemma.key AND total.pos = lemma.pos
        WHERE line.flaws = 0 AND line.gold = 0 ORDER BY line.id, token.i
    """)
    before: tuple | None = None                    # the line before, when it belongs to the same stanza
    for (line, is_verse, verse, _, tier, period, author, chapter, broken), group in groupby(rows, key=itemgetter(*range(9))):
        words = [row[9:] for row in group]
        score = _TIER[tier] + _PERIOD[period] + 2 * author + (0 if is_verse else 6) - 12 * broken + _words(words)
        whole = any(finite for *_, finite, _, _ in words)
        if is_verse:
            stanza = (chapter, verse)
            if not whole:
                score -= 6
            if before and before[0] == stanza and not before[1]:
                score -= 8                         # the first half had no verb: this half finishes its sentence
            before = (stanza, whole)
        if len(words) >= 3:
            yield line, round(score)


def _words(words: list[tuple]) -> float:
    n = len(words)
    lemmas = {row[4] for row in words}
    score = 0.0 if 4 <= n <= 9 else -3.0 * (4 - n if n < 4 else n - 9)
    score += 6 if any(row[3] for row in words) else 0 if any(row[2] for row in words) else -10
    score -= sum(1.5 for _, member, *_ in words if member)
    score -= sum(max(0.0, log10(rank or 100_000) - 2.5) * 2.5 for *_, rank in words)
    score -= 4 * sum(not flags & 1 for flags, *_ in words)
    if "yad" in lemmas and "tad" not in lemmas:
        score -= 6
    if lemmas & _NOT_FIRST or {"Siras", "Cid"} <= lemmas:
        score -= 30
    return score

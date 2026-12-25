"""Chooses the sentences that the reader and the checker are measured on.

A line qualifies when nothing in it is in doubt for a machine reason: no missing words, no damaged letters, every form
confirmed by the printed letters, every word fully tagged, 3 to 14 words, a predicate, and a text that occurs only
once in the corpus. That makes the set cleaner, and easier, than Sanskrit at large. The tags are still one annotator's.

The choice is fixed by a hash of the DCS sentence id. Half of it is for development; the other half is held out and
should be scored only to report a result. Both halves are left out of every count, every neighbour pair and all
example sentences. Vidyut's own data were trained on DCS, held-out sentences included, so anything using them has an
advantage that this split cannot remove.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import Counter

DEV, HELD_OUT = 1, 2                               # line.gold
SIZE = {True: 500, False: 250}                     # lines per half: classical, other
_SHARE = 0.3                                       # no work gives more than this part of a half,
_OF_WORK = 0.05                                    # nor more than this part of its own lines: readers need them too
_PREDICATE_KRT = ("ta", "tavat", "tavya", "aniya", "ya_gerundive")
_NOMINAL = ("n", "adj", "pron", "num")


def mark_feats(db: sqlite3.Connection) -> None:
    """Which tags make a predicate, and which leave something open."""
    db.execute("CREATE TEMP TABLE IF NOT EXISTS mark(feats INTEGER PRIMARY KEY, predicate INTEGER, finite INTEGER, open INTEGER)")
    db.execute("DELETE FROM mark")
    for feats_id, member, text in db.execute("SELECT id, member, features FROM feats").fetchall():
        f = json.loads(text)
        finite = "lakara" in f
        predicate = finite or f.get("case") == 1 and f.get("krt") in _PREDICATE_KRT
        is_open = not member and (f["pos"] in _NOMINAL and "case" not in f or f["pos"] == "v" and not finite and "krt" not in f)
        db.execute("INSERT INTO mark VALUES(?,?,?,?)", (feats_id, predicate, finite, is_open))


def choose(db: sqlite3.Connection) -> None:
    mark_feats(db)
    rows = db.execute("""
        SELECT line.id, line.dcs_id, work.id, line.is_verse, work.classical
        FROM line JOIN token ON token.line = line.id JOIN mark USING (feats)
             JOIN chapter ON chapter.id = line.chapter JOIN work ON work.id = chapter.work
        WHERE line.flaws = 0 AND line.text IN (SELECT text FROM line GROUP BY text HAVING count(*) = 1)
        GROUP BY line.id HAVING count(*) BETWEEN 3 AND 14 AND min(token.flags & 1) = 1 AND max(open) = 0 AND max(predicate) = 1
    """).fetchall()
    rows.sort(key=lambda row: hashlib.sha256(str(row[1]).encode()).digest())
    length = dict(db.execute("SELECT work, count(*) FROM line JOIN chapter ON chapter.id = line.chapter GROUP BY 1"))
    taken: Counter[tuple] = Counter()
    for line, _, work, is_verse, classical in rows:
        limit = SIZE[bool(classical)]
        of_work = min(limit * _SHARE, length[work] * _OF_WORK)
        half = min((DEV, HELD_OUT), key=lambda half: taken[work, is_verse, half])
        if taken[is_verse, classical, half] < limit and taken[work, is_verse, half] < of_work:
            taken[is_verse, classical, half] += 1
            taken[work, is_verse, half] += 1
            db.execute("UPDATE line SET gold = ? WHERE id = ?", (half, line))

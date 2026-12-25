"""The index of forms: every form that our own engine makes for the common words, so that any of them can be looked up."""

from __future__ import annotations

import json
import logging
import sqlite3
from collections.abc import Callable, Iterator
from typing import Any

from ..contracts import Features, NominalSpec, Table, VerbSpec
from ..text import normalize
from . import keys

log = logging.getLogger(__name__)

NOMINALS, VERBS = 6000, 1500                        # how many of the commonest words, besides all of our own
_TENSES = ("lat", "lan", "lrt", "lot", "vidhilin")
_BOOK_TENSES = ("lit", "lut", "lun", "lrn", "ashirlin")
_PASSIVE = ("lat", "lan", "lrt", "lot", "vidhilin")
_DECLINED = ("ta", "tavat", "at", "ana", "ya_passive", "tavya", "aniya", "ya_gerundive")
_OWN = 0.6                                          # popularity that only words of our own list reach
_FIXED = ("tva", "ya_absolutive", "tum")


class Index:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        self.features: dict[str, int] = {}
        self.failed: dict[str, int] = {}

    def add(self, n: int, features: Features, words: Iterator[str]) -> None:
        body = features.model_dump_json(exclude_none=True, exclude_defaults=True)
        f = self.features.get(body)
        if f is None:
            f = self.features[body] = len(self.features) + 1
            self.db.execute("INSERT INTO feature VALUES(?,?)", (f, body))
        self.db.executemany("INSERT OR IGNORE INTO form VALUES(?,?,?)", [(keys.plain_after_r(normalize(w)), n, f) for w in words])

    def tables(self, n: int, tables: list[Table], **extra: Any) -> None:
        for table in tables:
            for row in table.cells:
                for cell in row:
                    for form in cell.forms:
                        if form.status != "vedic":
                            self.add(n, form.features.model_copy(update=extra), iter((form.text.slp1,)))

    def tried(self, what: str, make: Callable[[], None]) -> None:
        """One word that the engine cannot handle must not stop the build; it is counted instead."""
        try:
            make()
        except Exception as error:
            self.failed[what] = self.failed.get(what, 0) + 1
            log.info("no %s: %r", what, error)


def _nominal(index: Index, n: int, spec: NominalSpec, forms: Any) -> None:
    index.tried("declension", lambda: index.tables(n, forms.decline(spec)))


def _verb(index: Index, n: int, spec: VerbSpec, forms: Any, full: bool) -> None:
    for lakara in _TENSES + (_BOOK_TENSES if full else ()):
        index.tried(f"{lakara} active", lambda: index.tables(n, forms.conjugate(spec, lakara)))
    for lakara in _PASSIVE if full else ("lat",):
        index.tried(f"{lakara} passive", lambda: index.tables(n, forms.conjugate(spec, lakara, "passive")))
    for krt in _FIXED:
        index.tried(krt, lambda: [index.add(n, f.features, iter((f.text.slp1,))) for f in forms.nonfinite(spec, krt)])
    for krt in _DECLINED if full else ("ta",):
        index.tried(krt, lambda: _participle(index, n, spec, krt, forms))


def _participle(index: Index, n: int, spec: VerbSpec, krt: str, forms: Any) -> None:
    made = forms.participle(spec, krt)
    if made is not None:
        index.tables(n, forms.decline(made), pos="adj", krt=krt, derived=spec.derived)


def fill(db: sqlite3.Connection, say: Callable[[str], None]) -> dict[str, Any]:
    """Fill `form`, `feature` and `form_skel`. Without the form engine the tables stay empty and the Kosha answers alone."""
    try:
        from .. import forms
        forms.decline, forms.conjugate, forms.nonfinite, forms.participle
    except (ImportError, AttributeError) as error:
        say(f"no form index: {error}")
        return {"words": 0, "note": "the form engine was not there; form look-up uses the Kosha only"}
    index = Index(db)
    chosen = db.execute("""SELECT n, pos, pop, body FROM entry WHERE pos NOT IN ('v', 'ind', 'prefix') ORDER BY pop DESC LIMIT ?""", (NOMINALS,)).fetchall()
    had = {n for n, *_ in chosen}                       # names of our own list are in no other index
    chosen += [x for x in db.execute("""SELECT n, pos, pop, body FROM entry WHERE pos = 'name' AND body LIKE '%"src":"indian_names"%'""") if x[0] not in had]
    chosen += db.execute("SELECT n, pos, pop, body FROM entry WHERE pos = 'v' ORDER BY pop DESC LIMIT ?", (VERBS,)).fetchall()
    for done, (n, pos, pop, raw) in enumerate(chosen, 1):
        body = json.loads(raw)
        if pos == "v" and "verb" in body:
            _verb(index, n, VerbSpec(**body["verb"]), forms, pop >= _OWN)
        elif "nominal" in body:
            _nominal(index, n, NominalSpec(**body["nominal"]), forms)
        if done % 1000 == 0:
            say(f"made the forms of {done} of {len(chosen)} words")
    best = db.execute("SELECT form.word, max(entry.pop) FROM form JOIN entry ON entry.n = form.n GROUP BY form.word")
    db.executemany("INSERT INTO form_skel VALUES(?,?,?)", ((keys.skeleton(w), w, pop) for w, pop in best.fetchall()))
    rows, words = db.execute("SELECT count(*), count(DISTINCT word) FROM form").fetchone()
    return {"words": len(chosen), "distinct_forms": words, "analyses": rows, "failed": index.failed}

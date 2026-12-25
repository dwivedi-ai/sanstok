"""Makes data/corpus.db from the DCS archive. Run again at any time; the old file is replaced only at the end."""

from __future__ import annotations

import csv
import io
import re
import sqlite3
import zipfile
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from datetime import date
from functools import lru_cache
from importlib.resources import files
from pathlib import Path

from ..paths import data_dir
from ..text import deva, normalize
from . import align, conllu, gold, picks, source
from .metre import verse_lines
from .spelling import a_stem, key
from .tags import POS, features, is_member
from .translit import to_slp1
from .works import facts, vedic_registers

SCHEMA_VERSION = 2
GAP, DAMAGED, UNJOINED = 1, 2, 4                   # line.flaws
SEEN, STOP, COMMA = 1, 2, 4                        # token.flags

Progress = Callable[[str, float], None]
Learned = dict[tuple[int, str], Counter[str]]


def build(progress: Progress = lambda say, share: None) -> None:
    archive_path = source.fetch(progress)
    target = data_dir() / "corpus.db"
    draft = target.with_suffix(".part")
    draft.unlink(missing_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        write(archive, draft, progress)
    draft.replace(target)
    progress("Corpus ready", 1.0)


def write(archive: zipfile.ZipFile, target: Path, progress: Progress = lambda say, share: None) -> None:
    """The whole build for one archive; tests call it with a small one."""
    db = sqlite3.connect(target)
    try:
        db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-100000; PRAGMA temp_store=FILE;")
        db.executescript((files(__package__) / "schema.sql").read_text(encoding="utf-8"))
        _read(db, archive, progress)
        progress("Choosing test sentences", 0.65)
        gold.choose(db)
        progress("Counting", 0.7)
        _count(db)
        progress("Choosing example sentences", 0.85)
        picks.choose(db)
        _describe(db)
        db.commit()
        db.executescript("ANALYZE; VACUUM;")
    finally:
        db.close()


def _read(db: sqlite3.Connection, archive: zipfile.ZipFile, progress: Progress) -> None:
    """Both passes over the texts, one chapter in memory at a time. Frees its tables before the counting needs room."""
    progress("Reading the words that stand free", 0.05)
    learned = _learn(archive)
    progress("Reading all texts", 0.2)
    _Loader(db, archive, learned).run(progress)
    for cache in (conllu.slp1, align.joins, _features):
        cache.cache_clear()


def _learn(archive: zipfile.ZipFile) -> Learned:
    """Forms really printed for a word with a tag, where DCS lists another one. Only words between spaces show this."""
    learned: Learned = defaultdict(Counter)
    for chapter in conllu.read(archive):
        for line in chapter.lines:
            for chunk in line.chunks:
                if len(chunk.words) == 1 and _known(word := chunk.words[0]):
                    form, _ = _free_form(word)
                    if form != align.pausa(word.listed):
                        learned[word.lemma_id, word.tag][form] += 1
    return learned


def _known(word: conllu.RawWord) -> bool:
    return word.listed not in ("_", "") and word.printed not in ("_", "")


def _free_form(word: conllu.RawWord) -> tuple[str, bool]:
    fitted = align.fit(word.printed, [align.choices(word.listed, word.lemma, word.tag)])
    if fitted is None:
        return align.undo(word.printed, word.listed), False
    return align.undo(word.printed, fitted.forms[0]), True


class _Ids:
    """Gives each distinct value a number, in order of appearance."""

    def __init__(self) -> None:
        self.of: dict = {}

    def __getitem__(self, value: object) -> int:
        return self.of.setdefault(value, len(self.of) + 1)


class _Loader:
    def __init__(self, db: sqlite3.Connection, archive: zipfile.ZipFile, learned: Learned) -> None:
        self.db, self.archive, self.learned = db, archive, learned
        self.forms, self.feats = _Ids(), _Ids()
        self.grammar = {row[0]: row[2] for row in _dictionary(archive)}
        self.lemma_pos: dict[int, Counter[tuple[str, str]]] = defaultdict(Counter)
        self.line_id = 0

    def run(self, progress: Progress) -> None:
        works = facts(self.archive)
        work_id = {title: n for n, title in enumerate(sorted(works), 1)}
        self.db.executemany(
            "INSERT INTO work(id, title, deva, genre, author, author_deva, tier, period, classical) VALUES(?,?,?,?,?,?,?,?,?)",
            [(work_id[w.title], w.title, _deva_title(w.title), w.genre, w.author, _deva_title(w.author), w.tier, w.period,
              w.classical) for w in works.values()],
        )
        registers = vedic_registers(self.archive)
        vedic = {title for title, w in works.items() if w.genre == "veda"}
        chapters = len(source.chapters(self.archive))
        for n, chapter in enumerate(conllu.read(self.archive)):
            self.db.execute("INSERT INTO chapter VALUES(?,?,?)", (chapter.id, work_id[chapter.work], chapter.name))
            verse = verse_lines([line.text for line in chapter.lines])
            if chapter.work in vedic and chapter.id in registers:
                verse = [registers[chapter.id]] * len(chapter.lines)
            for line, is_verse in zip(chapter.lines, verse, strict=True):
                self._line(chapter.id, line, is_verse)
            if n % 500 == 0:
                progress(f"Reading {chapter.work}", 0.2 + 0.45 * n / chapters)
        self._names()

    def _line(self, chapter: int, line: conllu.Line, is_verse: bool) -> None:
        self.line_id += 1
        places, flaws = _place(line)
        rows, i = [], 0
        for chunk, at in zip(line.chunks, places, strict=True):
            for word, form, seen, start, end in self._words(chunk, at):
                flags = SEEN * seen | {"fullStop": STOP, "comma": COMMA}.get(word.punct, 0)
                rows.append((
                    self.line_id, i, self.forms[form], word.lemma_id, self._feats(word, form), start, end, flags,
                ))
                self.lemma_pos[word.lemma_id][word.lemma, POS[word.upos]] += 1
                i += 1
        self.db.execute(
            "INSERT INTO line(id, dcs_id, chapter, verse, part, is_verse, flaws, text) VALUES(?,?,?,?,?,?,?,?)",
            (self.line_id, line.dcs_id, chapter, line.verse, line.part, is_verse, flaws, line.text),
        )
        self.db.executemany("INSERT INTO token VALUES(?,?,?,?,?,?,?,?)", rows)

    def _words(self, chunk: conllu.Chunk, at: int | None) -> Iterator[tuple[conllu.RawWord, str, bool, int | None, int | None]]:
        """Every word of a chunk with its free-standing form, whether print confirms it, and its place in the line."""
        words = chunk.words
        if len(words) == 1 and _known(words[0]):
            form, seen = _free_form(words[0])
            if is_member(words[0].tag):
                form = words[0].listed
            yield words[0], form, seen or form in self.learned.get((words[0].lemma_id, words[0].tag), ()), at, _end(at, chunk)
            return
        fitted = None
        if all(_known(w) for w in words):
            fitted = align.fit(chunk.printed, [self._choices(w) for w in words])
        for n, word in enumerate(words):
            listed = fitted.forms[n] if fitted else word.listed
            form = listed if is_member(word.tag) or listed in ("_", "") else align.pausa(listed)
            start, end = (fitted.spans[n] if fitted else (0, len(chunk.printed)))
            place = (at + start, at + end) if at is not None else (None, None)
            yield word, form, fitted is not None, *place

    def _choices(self, word: conllu.RawWord) -> list[str]:
        """Print first where it only corrects the spelling of the listed form (tarasvinAm for tarasviRAm)."""
        printed = [form for form, _ in self.learned.get((word.lemma_id, word.tag), Counter()).most_common(6)]
        same = [form for form in printed if align.fold(form) == align.fold(word.listed)]
        return [*same[:1], *align.choices(word.listed, word.lemma, word.tag), *printed]

    def _feats(self, word: conllu.RawWord, form: str) -> int:
        return self.feats[_features(word.upos, word.tag, form, word.lemma, self.grammar.get(word.lemma_id, ""))]

    def _names(self) -> None:
        self.db.executemany("INSERT INTO form VALUES(?,?,?,?)", (
            (n, normalize(form), form, key(form, None)) for form, n in self.forms.of.items()
        ))
        self.db.executemany("INSERT INTO feats VALUES(?,?,?,?)", ((n, *value) for value, n in self.feats.of.items()))
        about = {row[0]: row for row in _dictionary(self.archive)}
        for lemma_id, seen in self.lemma_pos.items():
            dcs, pos = seen.most_common(1)[0][0]
            _, _, grammar, prefixes, gloss = about.get(lemma_id, (0, "", "", "", ""))
            self.db.execute(
                "INSERT INTO lemma(id, slp1, dcs, pos, key, grammar, prefixes, gloss) VALUES(?,?,?,?,?,?,?,?)",
                (lemma_id, normalize(dcs), dcs, pos, key(dcs, pos), grammar, prefixes, gloss),
            )


@lru_cache(maxsize=200_000)
def _features(upos: str, tag: str, form: str, lemma: str, grammar: str) -> tuple[str, bool, str]:
    known = features(upos, tag, form, lemma, grammar)
    return tag, is_member(tag), known.model_dump_json(exclude_defaults=True)


def _end(at: int | None, chunk: conllu.Chunk) -> int | None:
    return None if at is None else at + len(chunk.printed)


def _place(line: conllu.Line) -> tuple[list[int | None], int]:
    """Where each chunk begins in the line, and what is wrong with the line."""
    flaws = DAMAGED if re.search(r"[^A-Za-z' ~]|[ZV]", line.text) else 0
    if any(len(c.words) == 1 and is_member(c.words[0].tag) for c in line.chunks):
        flaws |= UNJOINED
    places: list[int | None] = []
    at = 0
    text = f" {line.text} "
    for chunk in line.chunks:
        found = text.find(f" {chunk.printed} ", at)
        places.append(found if found >= 0 else None)
        if found < 0 or text[at:found].strip():
            flaws |= GAP
        at = found + len(chunk.printed) + 1 if found >= 0 else at
    if text[at:].strip():
        flaws |= GAP
    return places, flaws


def _dictionary(archive: zipfile.ZipFile) -> Iterator[tuple[int, str, str, str, str]]:
    with archive.open("lookup/dictionary.csv") as raw:
        rows = csv.reader(io.TextIOWrapper(raw, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
        next(rows)
        for row in rows:
            if row and row[0].isdigit():
                word, grammar, prefixes, gloss = (row[1:5] + [""] * 4)[:4]
                yield int(row[0]), word, grammar, to_slp1(prefixes), gloss


def _deva_title(title: str) -> str:
    if title.startswith("Commentary on "):
        return deva(_plain(title.removeprefix("Commentary on ").removeprefix("the "))) + " की टीका"
    return re.sub(r"[^() ,]+", lambda m: deva(_plain(m[0])), title)


def _plain(iast: str) -> str:
    return to_slp1(iast.lower()).replace("-", "")


def _count(db: sqlite3.Connection) -> None:
    """All statistics leave out the test sentences, so that nothing measured on them has seen them."""
    db.executescript(f"""
        CREATE TABLE form_count(form INTEGER, lemma INTEGER, feats INTEGER, n INTEGER, seen INTEGER,
                                PRIMARY KEY(form, lemma, feats)) WITHOUT ROWID;
        INSERT INTO form_count
          SELECT form, lemma, feats, count(*), sum(token.flags & {SEEN})
          FROM token JOIN line ON line.id = token.line WHERE line.gold = 0 GROUP BY 1, 2, 3;

        UPDATE lemma SET n = c.n FROM (SELECT lemma, sum(n) AS n FROM form_count GROUP BY 1) AS c WHERE c.lemma = lemma.id;
        CREATE INDEX lemma_key ON lemma(key, pos);
        CREATE INDEX form_key ON form(key);

        CREATE TEMP TABLE part AS
          SELECT token.lemma AS lemma, count(*) AS n,
                 sum(work.classical) AS classical, sum(work.classical AND NOT line.is_verse) AS prose
          FROM token JOIN line ON line.id = token.line JOIN chapter ON chapter.id = line.chapter
               JOIN work ON work.id = chapter.work
          WHERE line.gold = 0 GROUP BY 1;
        CREATE TABLE total(key TEXT, pos TEXT, n INTEGER, classical INTEGER, prose INTEGER, rank INTEGER,
                           classical_rank INTEGER, PRIMARY KEY(key, pos)) WITHOUT ROWID;
        INSERT INTO total(key, pos, n, classical, prose)
          SELECT key, pos, sum(part.n), sum(classical), sum(prose) FROM lemma JOIN part ON part.lemma = lemma.id GROUP BY 1, 2;
    """)
    _count_participles(db)
    db.executescript("""
        INSERT INTO total(key, pos, n, classical, prose)
          SELECT key, '', sum(n), sum(classical), sum(prose) FROM total GROUP BY 1;
        CREATE TEMP TABLE ranked AS
          SELECT key, pos, rank() OVER (PARTITION BY pos = '' ORDER BY n DESC) AS r,
                 rank() OVER (PARTITION BY pos = '' ORDER BY classical DESC) AS c FROM total;
        UPDATE total SET rank = r, classical_rank = c FROM ranked WHERE ranked.key = total.key AND ranked.pos = total.pos;

        UPDATE work SET lines = c.lines, verse_lines = c.verse FROM (
          SELECT work, count(*) AS lines, sum(is_verse) AS verse FROM line JOIN chapter ON chapter.id = line.chapter GROUP BY 1
        ) AS c WHERE c.work = work.id;
        UPDATE work SET words = c.words FROM (
          SELECT work, count(*) AS words FROM token JOIN line ON line.id = token.line JOIN chapter ON chapter.id = line.chapter
          GROUP BY 1
        ) AS c WHERE c.work = work.id;
        CREATE INDEX chapter_work ON chapter(work);
        CREATE INDEX line_chapter ON line(chapter);
        CREATE INDEX line_gold ON line(gold) WHERE gold > 0;
    """)
    _count_pairs(db)


def _count_participles(db: sqlite3.Connection) -> None:
    """gata, prasidDa and their like: DCS files them under the verb, a dictionary also has them as adjectives."""
    rows = db.execute("""
        SELECT form.slp1, count(*), sum(work.classical), sum(work.classical AND NOT line.is_verse)
        FROM token JOIN feats ON feats.id = token.feats JOIN form ON form.id = token.form JOIN line ON line.id = token.line
             JOIN chapter ON chapter.id = line.chapter JOIN work ON work.id = chapter.work
        WHERE line.gold = 0 AND json_extract(feats.features, '$.krt') = 'ta' GROUP BY 1
    """)
    sums: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for form, *counts in rows:
        if stem := a_stem(form):
            sums[key(stem, "adj")] = [old + new for old, new in zip(sums[key(stem, "adj")], counts, strict=True)]
    db.executemany(
        """INSERT INTO total(key, pos, n, classical, prose) VALUES(?, 'adj', ?, ?, ?) ON CONFLICT(key, pos) DO UPDATE
           SET n = n + excluded.n, classical = classical + excluded.classical, prose = prose + excluded.prose""",
        ((stem, *counts) for stem, counts in sums.items()),
    )


def _count_pairs(db: sqlite3.Connection) -> None:
    """Neighbours inside a line, members of compounds included. A line with words missing is left out."""
    db.executescript(f"""
        CREATE TABLE word(id INTEGER PRIMARY KEY, key TEXT UNIQUE, first INTEGER DEFAULT 0, second INTEGER DEFAULT 0);
        INSERT INTO word(key) SELECT DISTINCT key FROM lemma ORDER BY key;
        CREATE TEMP TABLE word_of AS SELECT lemma.id AS lemma, word.id AS word FROM lemma JOIN word USING (key);
        CREATE UNIQUE INDEX temp.word_of_lemma ON word_of(lemma);
        CREATE TABLE pair(a INTEGER, b INTEGER, n INTEGER, PRIMARY KEY(a, b)) WITHOUT ROWID;
        INSERT INTO pair
          SELECT x.word, y.word, count(*) FROM token AS s
            JOIN token AS t ON t.line = s.line AND t.i = s.i + 1
            JOIN line ON line.id = s.line AND line.gold = 0 AND line.flaws & {GAP} = 0
            JOIN word_of AS x ON x.lemma = s.lemma JOIN word_of AS y ON y.lemma = t.lemma
          GROUP BY 1, 2 ORDER BY 1, 2;
        UPDATE word SET first = c.n FROM (SELECT a, sum(n) AS n FROM pair GROUP BY 1) AS c WHERE c.a = word.id;
        UPDATE word SET second = c.n FROM (SELECT b, sum(n) AS n FROM pair GROUP BY 1) AS c WHERE c.b = word.id;
        INSERT INTO meta SELECT 'pairs', coalesce(sum(n), 0) FROM pair;
    """)


def _describe(db: sqlite3.Connection) -> None:
    def one(sql: str) -> int:
        return db.execute(sql).fetchone()[0]

    db.executemany("INSERT INTO meta VALUES(?,?)", [
        ("schema", str(SCHEMA_VERSION)), ("built", date.today().isoformat()), ("dcs_commit", source.COMMIT),
        ("words", str(one("SELECT count(*) FROM token"))), ("lines", str(one("SELECT count(*) FROM line"))),
        ("words_seen", str(one(f"SELECT count(*) FROM token WHERE flags & {SEEN}"))),
        ("test_lines", str(one("SELECT count(*) FROM line WHERE gold > 0"))),
    ])



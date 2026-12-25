"""Questions the rest of the program asks the corpus. All words are SLP1; saMgam and saNgam get the same answer."""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Collection, Iterator
from itertools import groupby
from math import log2
from operator import itemgetter
from typing import Literal

from ..contracts import Bi, Features, Pos, VerbSpec
from . import align, roots, store
from .models import CorpusExample, CorpusWord, GoldSentence, Homonym, Work
from .spelling import key

Scope = Literal["all", "classical", "prose"]
_COLUMN = {"all": "n", "classical": "classical", "prose": "prose"}
_NOMINAL = ("n", "adj", "pron", "num", "name")
_ASKED = ("gender", "case", "number", "person", "lakara", "voice", "krt")
_HALF = {"dev": 1, "held_out": 2}
_HOMONYM = "SELECT id, slp1, dcs, pos, grammar, prefixes, gloss, n FROM lemma"


# ------------------------------------------------------------------ counts

def _dcs_pos(pos: Pos | None) -> str:
    """DCS files names under nouns and prefixes under particles."""
    return {"name": "n", "prefix": "ind", None: ""}.get(pos, pos)


def _keys(slp1: str, pos: Pos | None) -> tuple[str, ...]:
    """The spellings to look under. A verb may come as "A-gam"."""
    if "-" in slp1:
        return tuple({key(word, "v") for word in roots.joined(slp1)})
    return tuple({key(slp1, p) for p in ((pos,) if pos else ("n", "ind", "pron", "v"))})


def _total(slp1: str, pos: Pos | None, column: str) -> int | None:
    rows = _under(slp1, pos, f"SELECT pos, {column}, n FROM total")
    return max(rows, key=itemgetter(2))[1] if rows else None


def _under(slp1: str, pos: Pos | None, select: str) -> list[tuple]:
    """Rows of the word class asked for. If DCS knows the word only as another class (sva, namas), those; never a verb."""
    db, asked = store.connection(), _dcs_pos(pos)
    keys = _keys(slp1, pos)
    rows = db.execute(f"{select} WHERE key IN ({_marks(keys)}) AND pos = ?", (*keys, asked)).fetchall()
    if rows or pos in ("v", None):
        return rows
    keys = _keys(slp1, None)
    return db.execute(f"{select} WHERE key IN ({_marks(keys)}) AND pos NOT IN ('v', '')", keys).fetchall()


def _marks(values: Collection) -> str:
    return ",".join("?" * len(values))


def lemma_count(slp1: str, pos: Pos | None = None, scope: Scope = "all") -> int:
    """How often a dictionary word occurs, all homonyms of that word class together; see `homonyms` to part them.

    Verbs with prefixes may be given joined or as "A-gam". A verb of the tenth class or a causative needs its DCS
    spelling (kaTay, gamay), or use `verb_count`. A past participle counts under its verb, and once more as an
    adjective: DCS has no word "gata", but `lemma_count("gata", "adj")` counts gataH, gatA, gatena and so on.
    """
    return _total(slp1, pos, _COLUMN[scope]) or 0


def rank(slp1: str, pos: Pos | None = None, scope: Literal["all", "classical"] = "all") -> int | None:
    """1 is the commonest word. With `pos` None homonyms of every class are ranked as one word. None = not in DCS."""
    return _total(slp1, pos, "rank" if scope == "all" else "classical_rank")


def homonyms(slp1: str, pos: Pos | None = None) -> list[Homonym]:
    """The DCS words spelled so, commonest first, each with its own count."""
    if pos is None:
        keys = _keys(slp1, None)
        rows = store.connection().execute(f"{_HOMONYM} WHERE key IN ({_marks(keys)})", keys).fetchall()
    else:
        rows = _under(slp1, pos, _HOMONYM)
    return [Homonym(*row) for row in sorted(rows, key=itemgetter(7), reverse=True)]


def verb_count(spec: VerbSpec) -> int:
    """Occurrences of a verb, all forms and participles, with its prefixes and as causative and so on."""
    return sum(word.count for word in verb_lemmas(spec))


def verb_lemmas(spec: VerbSpec) -> list[Homonym]:
    """The DCS words that stand for a verb of ours: A + gam is Agam, class 10 kaT is kaTay, causative BU is BAvay.

    Roots spelled alike are told apart by class: as "be" from as "throw", vikaroti from vikirati.
    """
    keys = tuple({key(spelling, "v") for spelling in roots.spellings(spec)})
    rows = store.connection().execute(f"{_HOMONYM} WHERE key IN ({_marks(keys)}) AND pos = 'v' ORDER BY n DESC", keys)
    found = [Homonym(*row) for row in rows]
    if (only := roots.bare_id(spec)) is not None:
        return [word for word in found if word.id == only]
    return roots.of_class(spec, [word for word in found if roots.has_prefixes(word, spec)] or found)


def form_count(
    form: str, lemma: str | None = None, features: Features | None = None, *, ids: Collection[int] = (), printed: bool = True,
) -> int:
    """How often a form occurs, as a word of its own or as the end of a compound; bare stems inside compounds are not forms.

    `features` counts only the uses with that meaning. What DCS does not mark (pada, causative) is not compared.
    `ids` names the DCS words instead of `lemma`; verbs need it when DCS files them elsewhere: kaTayati is under kaTay,
    so ask `verb_lemmas` first. `printed` leaves out forms that only DCS's program proposes and the text does not confirm.
    """
    tags = store.tags()
    rows = store.connection().execute(
        """SELECT form_count.feats, form_count.n, form_count.seen, lemma.id, lemma.key, lemma.pos FROM form
           JOIN form_count ON form_count.form = form.id JOIN lemma ON lemma.id = form_count.lemma WHERE form.key = ?""", (key(align.pausa(form), None),),
    )
    total = 0
    for feats, n, seen, lemma_id, lemma_key, pos in rows:
        member, found = tags[feats]
        right_word = lemma_id in ids if ids else lemma is None or key(lemma, pos) == lemma_key
        if right_word and not member and (features is None or agrees(features, found)):
            total += seen if printed else n
    return total


def agrees(asked: Features, found: Features) -> bool:
    """Is `found`, a DCS tag, an instance of `asked`? Fields left open in `asked`, and genders DCS leaves open, pass."""
    if asked.pos != found.pos and not (asked.pos in _NOMINAL and found.pos in _NOMINAL):
        return False
    for name in _ASKED:
        want, have = getattr(asked, name), getattr(found, name)
        if want is None or want == have or name == "gender" and have is None:
            continue
        if name == "voice" and (have is None or (want, have) == ("impersonal", "passive")):
            continue
        return False
    return not (found.derived and asked.derived and found.derived != asked.derived)


# ------------------------------------------------------------------ neighbours

def follows(lemma_a: str, lemma_b: str) -> float:
    """How much more often b comes right after a than chance would have it, in doublings. 0.0 = no evidence.

    3.0 means about eight times as often, a negative number that the two avoid each other. Rare pairs stay near 0:
    one is added to both counts. Members of compounds count as neighbours. Homonyms are one word here.
    """
    db = store.connection()
    a, b = _word(lemma_a), _word(lemma_b)
    if a is None or b is None:
        return 0.0
    seen = db.execute("SELECT n FROM pair WHERE a = ? AND b = ?", (a[0], b[0])).fetchone()
    pairs = int(db.execute("SELECT value FROM meta WHERE key = 'pairs'").fetchone()[0])
    expected = a[1] * b[2] / pairs
    return log2(((seen[0] if seen else 0) + 1) / (expected + 1))


def _word(lemma: str) -> tuple[int, int, int] | None:
    """Its id, and how often it stands first and second in a pair."""
    keys = _keys(lemma, None)
    return store.connection().execute(
        f"SELECT id, first, second FROM word WHERE key IN ({_marks(keys)}) ORDER BY first + second DESC LIMIT 1", keys
    ).fetchone()


# ------------------------------------------------------------------ sentences

def examples(
    lemma: str, features: Features | None = None, limit: int = 3, *, pos: Pos | None = None, ids: Collection[int] = (),
) -> list[CorpusExample]:
    """Real lines that show a word, best for a beginner first: short, whole, from known literature, common words around it.

    With `features` only lines where the word has that form. At most five lines are kept per form. `ids` (from
    `homonyms` or `verb_lemmas`) replaces the spelling, to show one of several homonyms.
    """
    tags = store.tags()
    ids = tuple(ids) or tuple(word.id for word in homonyms(lemma, pos))
    rows = store.connection().execute(
        f"SELECT q, line, feats FROM example WHERE lemma IN ({_marks(ids)}) AND place <= ? ORDER BY q DESC, line",
        (*ids, limit + 1),                         # one to spare: two works may share a line
    ).fetchall()
    fits = {f for f in {row[2] for row in rows} if not tags[f][0] and (features is None or agrees(features, tags[f][1]))}
    free = [row for row in rows if row[2] in fits]
    if features is None and not free:
        free = rows                                # the word lives only inside compounds
    out: dict[str, CorpusExample] = {}             # by text: works quote each other
    for q, line in _varied(free):
        if len(out) >= limit:
            break
        example = _example(line, q, frozenset(ids), features)
        out.setdefault(example.text, example)
    return list(out.values())


def _varied(rows: list[tuple[int, int, int]]) -> Iterator[tuple[int, int]]:
    """Best first, but another form of the word is worth five points: agacCat, gacCati, gatvA rather than one thrice."""
    given: set[int] = set()
    shown: Counter[int] = Counter()
    while True:
        best = None
        for q, line, feats in rows:                # sorted by q: stop once no later row can win
            if best and q <= best[0]:
                break
            if line not in given and (not best or q - 5 * shown[feats] > best[0]):
                best = q - 5 * shown[feats], q, line, feats
        if not best:
            return
        _, q, line, feats = best
        given.add(line)
        shown[feats] += 1
        yield q, line


def _example(line: int, q: int, ids: frozenset[int], features: Features | None) -> CorpusExample:
    dcs_id, text, work, location, is_verse, _, words = _line(line)
    hits = tuple(
        n for n, w in enumerate(words)
        if w.lemma_id in ids and (features is None or not w.member and agrees(features, w.features))
    )
    return CorpusExample(dcs_id, text, words, hits, work, location, work.period, "verse" if is_verse else "prose", q)


_LINES = """
    SELECT line.id, line.dcs_id, line.text, chapter.work, chapter.name, line.verse, line.part, line.is_verse, line.flaws
    FROM line JOIN chapter ON chapter.id = line.chapter
"""
_WORDS = """
    SELECT token.line, form.slp1, lemma.slp1, lemma.id, token.feats, token.start, token.end, token.flags
    FROM token JOIN form ON form.id = token.form JOIN lemma ON lemma.id = token.lemma
"""


def _line(line: int) -> tuple:
    db = store.connection()
    row = db.execute(_LINES + "WHERE line.id = ?", (line,)).fetchone()
    return _whole(row, db.execute(_WORDS + "WHERE token.line = ? ORDER BY token.i", (line,)))


def _whole(row: tuple, words: object) -> tuple:
    _, dcs_id, text, work, chapter, verse, part, is_verse, flaws = row
    tags = store.tags()
    found = tuple(
        CorpusWord(form, lemma, lemma_id, tags[feats][1], tags[feats][0], start, end, bool(flags & 1))
        for _, form, lemma, lemma_id, feats, start, end, flags in words
    )
    place = f"{chapter}, {verse}.{part}" if verse else chapter
    return dcs_id, text, _works()[work], place, bool(is_verse), flaws, found


def _gold(parts: tuple) -> GoldSentence:
    dcs_id, text, work, place, is_verse, flaws, words = parts
    return GoldSentence(dcs_id, text, words, work, place, "verse" if is_verse else "prose", flaws == 0)


def sentences(work: str | None = None, prose: bool | None = None, *, held_out: bool = False) -> Iterator[GoldSentence]:
    """All analysed lines in the order of the texts. `work` is a title as in `works()`, Devanagari or IAST.

    Held-out test sentences are skipped, so that nobody tunes on them by accident.
    """
    db = store.connection()
    where, args = ["1" if held_out else f"line.gold <> {_HALF['held_out']}"], []
    if work is not None:
        where.append("chapter.work = (SELECT id FROM work WHERE title = ? OR deva = ?)")
        args += [work, work]
    if prose is not None:
        where.append("line.is_verse = ?")
        args.append(not prose)
    lines = db.execute(_LINES + f"WHERE {' AND '.join(where)} ORDER BY line.id", args)
    while batch := lines.fetchmany(500):
        words = db.execute(
            _WORDS + f"WHERE token.line IN ({_marks(batch)}) ORDER BY token.line, token.i", [r[0] for r in batch]
        )
        by_line = {line: list(group) for line, group in groupby(words, key=itemgetter(0))}
        for row in batch:
            yield _gold(_whole(row, by_line.get(row[0], ())))


def gold_sample(
    n: int, prose: bool | None = True, classical: bool | None = True, seed: int = 0, part: Literal["dev", "held_out"] = "dev",
) -> list[GoldSentence]:
    """Test sentences that no count, pair or example has seen. How they were chosen: see corpus/gold.py.

    Tune on `dev`; score `held_out` only to report. The same arguments always give the same sentences. None = both.
    There are at most 500 of each kind per part (250 for texts that are not classical).
    """
    where, args = ["line.gold = ?"], [_HALF[part]]
    if prose is not None:
        where.append("line.is_verse = ?")
        args.append(not prose)
    if classical is not None:
        where.append("work.classical = ?")
        args.append(classical)
    rows = store.connection().execute(
        f"""SELECT line.id FROM line JOIN chapter ON chapter.id = line.chapter JOIN work ON work.id = chapter.work
            WHERE {' AND '.join(where)} ORDER BY line.id""", args,
    )
    ids = [line for line, in rows]
    random.Random(seed).shuffle(ids)
    return [_gold(_line(line)) for line in ids[:n]]


# ------------------------------------------------------------------ works

def works() -> list[Work]:
    return list(_works().values())


def _works() -> dict[int, Work]:
    return store.cached("works", _load_works)


def _load_works() -> dict[int, Work]:
    rows = store.connection().execute(
        "SELECT id, title, deva, author, author_deva, genre, period, lines, verse_lines, words FROM work WHERE lines > 0"
    )
    out = {}
    for work, title, deva, author, author_deva, genre, period, lines, verse_lines, words in rows:
        share = verse_lines / lines
        register = "verse" if share > 0.9 else "prose" if share < 0.1 else "mixed"
        by = Bi(hi=author_deva, en=author) if author else None
        out[work] = Work(work, Bi(hi=deva, en=title), by, genre, period, register, round(share, 3), lines, words)
    return out

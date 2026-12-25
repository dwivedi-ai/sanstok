"""The lessons are data; these tests are the only thing between a typing slip and the learner.

What they do not cover: whether a sentence is well formed as a whole (agreement, choice of case, idiom), whether the
Hindi and English say the same, and whether the lists of accepted answers are complete. A teacher has to read for those.
"""

from __future__ import annotations

import re
from functools import lru_cache

import pytest
import yaml

import sanskrit_words as sw
from lesson_files import FOLDER, build, expand, lesson_paths, read, same, slp1, syllabus, words_of
from unjoin import unjoin

from sanstok.text import normalize


def load(path) -> dict:
    """A file that cannot be read fails its own test_shape and leaves the other lessons alone."""
    try:
        return read(path)
    except yaml.YAMLError:
        return {"id": path.stem, "steps": []}


LESSONS = {p.stem: load(p) for p in lesson_paths()}
PLACEMENT = FOLDER / "placement.yaml"
DEVA = re.compile(r"[\u0900-\u0963\u0966-\u097F]+")
LETTER = re.compile(r"(?![नच]$).[्ंः]?")       # a single letter talked about, not a word
BOLD = re.compile(r"\*\*([^*]+)\*\*")
ALSO = " (also accepted)"                         # a synonym in the answer list may be a word not taught yet
BASIC = {"case.1.s", "tense.lat.3.s"}              # a word explained in this form is met; its other forms follow the skills
lesson_ids = pytest.mark.parametrize("lid", list(LESSONS))
word_ids = pytest.mark.parametrize("lid", [k for k in LESSONS if k[0] in "ABC"])     # D and E: test_stage_de.py


# ------------------------------------------------------------------ finding the Sanskrit

def exercises(raw: dict) -> list[dict]:
    return [s["exercise"] for s in raw["steps"] if "exercise" in s]


def texts(node):
    """Every {hi, en} pair below this node."""
    if isinstance(node, dict):
        if set(node) == {"hi", "en"}:
            yield node
        else:
            for v in node.values():
                yield from texts(v)
    elif isinstance(node, list):
        for v in node:
            yield from texts(v)


def bold_phrases(text: str) -> list[list[str]]:
    """Sanskrit in running text. Bold marks Sanskrit; -आमि is an ending; ~~x~~ is a mistake shown on purpose."""
    text = re.sub(r"~~.*?~~", " ", text)
    out = []
    for part in BOLD.findall(text):
        whole = " ".join(w for w in part.split() if not w.startswith("-") and not w.endswith("-"))
        out += phrases_in(whole)
    return out


def bold_words(text: str) -> list[str]:
    return [w for phrase in bold_phrases(text) for w in phrase]


def phrases_in(text: str) -> list[list[str]]:
    """Runs of words with no punctuation between them: joins happen only inside such a run."""
    runs = (DEVA.findall(run) for run in re.split(r"[^\u0900-\u0963\u0966-\u097F\s_]+", text))
    return [words for run in runs if (words := [w for w in run if not LETTER.fullmatch(w)])]


def shown_in(text: str) -> set[str]:
    """Words introduced with a meaning: `**शब्दः** = अर्थ`, or in a row of a markdown table."""
    found = set()
    for line in text.splitlines():
        parts = BOLD.findall(line) if line.lstrip().startswith("|") else re.findall(r"\*\*([^*]+)\*\*\s*=", line)
        for part in parts:
            found |= {sw.tidy(slp1(w)) for w in DEVA.findall(part) if not part.startswith("-")}
    return found


def phrases(raw: dict) -> list[tuple[str, list[str]]]:
    """(place, words in SLP1 as written) for all Sanskrit a learner reads or must write."""
    out = []

    def add(place, found):
        out.extend((place, [sw.tidy(slp1(w)) for w in words]) for words in found)

    for i, step in enumerate(raw["steps"], 1):
        place = f"step {i}"
        for pair in texts({k: v for k, v in step.items() if k != "exercise"}):
            add(place, bold_phrases(pair["hi"]) + bold_phrases(pair["en"]))
        if ex := step.get("example"):
            add(place, phrases_in(ex["text"]))
        if ex := step.get("exercise"):
            place = ex["id"]
            for pair in texts(ex):
                add(place, bold_phrases(pair["hi"]) + bold_phrases(pair["en"]))
            for option in ex.get("options", []):
                add(place, phrases_in(option) if ex["kind"] == "order" else bold_phrases(option))
            if ex["kind"] not in {"fix", "letter"}:
                add(place, phrases_in(ex.get("show", "")))
            if ex["kind"] not in {"choose", "match", "from_sanskrit"}:
                sentences = [s for a in ex.get("answers", []) for s in expand(a)]
                for n, sentence in enumerate(sentences):
                    add(place if n == 0 else f"{place}{ALSO}", phrases_in(sentence))
    return out


def sanskrit(raw: dict) -> list[tuple[str, str]]:
    return [(place, word) for place, words in phrases(raw) for word in words]


def words_apart(lid: str, *vocabularies) -> set[tuple[str, str]]:
    """(place, word) with joined words undone, once the learner has met joining. Each vocabulary is tried in turn;
    a phrase that none of them can read stays as it is written."""
    if not any(s.startswith("sandhi.") for s in known(lid)[1]):
        return set(sanskrit(LESSONS[lid]))
    out = set()
    for place, words in phrases(LESSONS[lid]):
        readings = (unjoin(words, v.__contains__) for v in vocabularies)
        out |= {(place, w) for w in next((r for r in readings if r), words)}
    return out


# ------------------------------------------------------------------ what the learner knows by a lesson

@lru_cache(maxsize=None)
def known(lid: str):
    """Entries taught, skills met and forms shown, up to and including this lesson."""
    entries = {e for e in sw.lexicon() if e.endswith(".name")}
    skills, shown = set(), set()
    for other, plan in syllabus().items():
        if other > lid:
            break
        entries |= set(plan["words"])
        skills |= set(plan["skills"])
        for step in LESSONS.get(other, {}).get("steps", []):
            if step["kind"] == "explain":
                shown |= shown_in(step["text"]["hi"])
    for word in list(skills):                     # tense.lrt opens every person of the future
        if word.count(".") == 1 and word.startswith("tense."):
            skills |= {f"{word}.{p}.{n}" for p in (1, 2, 3) for n in "sdp"}
    return entries, skills, shown


@lru_cache(maxsize=None)
def uses(entries: frozenset):
    return sw.all_uses(e for e in entries if e in sw.lexicon())


def stems() -> set[str]:
    out = set()
    for word in sw.lexicon().values():
        for spec in (word.get("nominal"), word.get("verb")):
            if spec:
                out |= {spec.get("stem"), spec.get("root"), spec.get("feminine")}
    return {sw.tidy(w) for w in out - {None}}


# ------------------------------------------------------------------ tests

def test_syllabus():
    plan = syllabus()
    assert list(plan) == sorted(plan)
    seen = {}
    for lid, entry in plan.items():
        assert set(entry) == {"id", "title", "goal", "minutes", "needs", "words", "skills", "writer"}, lid
        assert all(n in plan and n < lid for n in entry["needs"]), f"{lid}: needs must come earlier, so there is no cycle"
        assert lid == "A01" or entry["needs"], lid
        for word in entry["words"]:
            assert normalize(word.rsplit(".", 1)[0]) == word.rsplit(".", 1)[0], f"{word}: spelling of entry ids"
            assert word not in seen, f"{word} is taught in {seen[word]} and again in {lid}"
            seen[word] = lid


def nameless(skills) -> set[str]:
    names = read(FOLDER / "skills.yaml")["skills"]
    entries = {w for e in syllabus().values() for w in e["words"]}
    return {s for s in skills if (s[5:] not in entries if s.startswith("word:") else s not in names)}


def test_syllabus_skills_have_names():
    assert not nameless(s for e in syllabus().values() for s in e["skills"])


@lesson_ids
def test_skills_have_names(lid):
    assert not nameless(s for ex in exercises(LESSONS[lid]) for s in ex["skills"])


@lesson_ids
def test_shape(lid):
    raw = LESSONS[lid]
    lesson = build(raw)
    assert lesson.id == lid
    exs = exercises(raw)
    assert 9 <= len(exs) <= 15, len(exs)          # 8 to 14, and the writing at the end
    assert len({e["kind"] for e in exs}) >= 5
    assert [e["id"] for e in exs] == [f"{lid}-{i}" for i in range(1, len(exs) + 1)]
    assert raw["steps"][-1]["kind"] == "write" and exs[-1]["kind"] == "free_write"


@lesson_ids
def test_exercises(lid):
    for ex in exercises(LESSONS[lid]):
        kind, answers, options, eid = ex["kind"], ex.get("answers", []), ex.get("options", []), ex["id"]
        if kind == "free_write":
            assert not answers, eid
            continue
        assert answers and ex.get("hints"), eid
        if kind == "choose":
            assert len(options) >= 2 and all(0 <= int(a) < len(options) for a in answers), eid
        elif kind == "match":
            assert all(o.count("|") == 1 for o in options) and answers == [str(i) for i in range(len(options))], eid
            for side in (0, 1):
                assert len({o.split("|")[side] for o in options}) == len(options), f"{eid}: a pair fits twice"
        elif kind == "order":
            tray = sorted(words_of(slp1(" ".join(options))))
            assert any(sorted(words_of(slp1(s.replace("_", " ")))) == tray for a in answers for s in expand(a)), eid
        elif kind == "from_sanskrit":
            assert {a[:3] for a in answers} == {"hi:", "en:"} and ex.get("show"), eid
        elif kind == "fill":
            assert "___" in ex["show"], eid
        elif kind == "fix":
            wrong = slp1(ex["show"])
            assert not any(same(slp1(s), wrong) for a in answers for s in expand(a)), f"{eid}: the mistake is accepted"
        assert sum(len(expand(a)) for a in answers) <= 80, eid


@lesson_ids
def test_hints_do_not_give_the_answer(lid):
    for ex in exercises(LESSONS[lid]):
        if ex["kind"] in {"choose", "match", "from_sanskrit", "free_write"}:
            continue
        asked = set(bold_words(ex["prompt"]["hi"])) | set(DEVA.findall(ex.get("show", "") + " ".join(ex.get("options", []))))
        for answer in ex["answers"]:
            for sentence in expand(answer):
                words = set(DEVA.findall(sentence)) - asked
                for hint in ex["hints"]:
                    told = words & set(bold_words(hint["hi"]) + bold_words(hint["en"]))
                    assert not told or told != words, f"{ex['id']}: {told}"


@lesson_ids
def test_both_languages(lid):
    for pair in texts(LESSONS[lid]):
        assert pair["hi"].strip() and pair["en"].strip(), pair
        assert DEVA.search(pair["hi"]), pair
        plain = BOLD.sub("", re.sub(r"~~.*?~~", "", pair["en"]))
        assert not re.search(r"[\u0900-\u097F]{2}", re.sub(r"“[^”]*”", "", plain)), f"Hindi left in the English: {pair['en']}"
        assert set(BOLD.findall(pair["hi"])) == set(BOLD.findall(pair["en"])), f"Sanskrit differs: {pair}"


@word_ids
def test_every_form_exists(lid):
    everything = uses(frozenset(sw.lexicon())).keys() | stems()
    assert not {(p, w) for p, w in words_apart(lid, everything) if w not in everything}


@word_ids
def test_nothing_before_it_is_taught(lid):
    entries, skills, shown = known(lid)
    everything = uses(frozenset(sw.lexicon()))
    shown = shown | {w for pair in texts(LESSONS[lid]) for w in shown_in(pair["hi"])}
    can = uses(frozenset(entries | {u.entry for w in shown for u in everything.get(w, ()) if u.needs & BASIC}))
    shown |= stems() | {w for w in everything if w.endswith("vAdane") and "time.clock" in skills}
    shown_groups = {(u.entry, u.group) for w in shown for u in can.get(w, ()) if u.group}
    taught = shown | {w for w, us in can.items() if any(u.needs <= skills for u in us)}
    early = set()
    for place, word in words_apart(lid, taught, everything.keys() | stems()):
        if word in shown or place.endswith(ALSO):
            continue
        fits = [u for u in can.get(word, ()) if u.needs <= skills]
        if not fits:
            early.add((place, word, "not taught yet"))
        elif all(u.group and (u.entry, u.group) not in shown_groups for u in fits):
            early.add((place, word, "show this verb's form once"))
    assert not early


def test_placement():
    raw = read(PLACEMENT)
    ids = [i["id"] for i in raw["items"]]
    assert len(ids) == len(set(ids)) == 14
    everything = uses(frozenset(sw.lexicon()))
    for item in raw["items"]:
        for pair in texts(item):
            assert pair["hi"].strip() and pair["en"].strip(), item["id"]
        assert set(item["skills"]) <= set(read(FOLDER / "skills.yaml")["skills"]), item["id"]
        if item["kind"] == "to_sanskrit":
            answers = [s for a in item["answers"] + item.get("retry", []) for s in expand(a)]
            missing = {w for s in answers for w in DEVA.findall(s) if sw.tidy(slp1(w)) not in everything}
            assert not missing, item["id"]

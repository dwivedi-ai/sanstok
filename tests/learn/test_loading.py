"""Reading the lessons: the short notation, broken files, files that change. Course content itself is tested in tests/lessons."""

import os
import shutil

import pytest

from sanstok.learn import lesson, lessons, loading, patterns, problems
from sanstok.learn.patterns import PatternError, expand, units
from sanstok.paths import content_dir


@pytest.mark.parametrize(("pattern", "sentences"), [
    ("(रामः/नृपः) गच्छति", ["रामः गच्छति", "नृपः गच्छति"]),
    ("[अहं] पठामि", ["अहं पठामि", "पठामि"]),
    ("[अद्य/अधुना] पठामि", ["अद्य पठामि", "अधुना पठामि", "पठामि"]),
    ("(क [ख]/ग) घ", ["क ख घ", "क घ", "ग घ"]),
    ("पित्रा_सह_[एव] याति", ["पित्रा_सह_एव याति", "पित्रा_सह याति"]),
])
def test_patterns(pattern, sentences):
    assert expand(pattern) == sentences


@pytest.mark.parametrize("pattern", ["(क/ख", "क)", "क/ख", "[क", "(क/ख]", "(क/ख/ग/घ/ङ/च/छ)" * 5])
def test_bad_patterns_are_refused(pattern):
    with pytest.raises(PatternError):
        expand(pattern)


def test_units_keep_tied_words_together():
    assert units("rAmaH_ca gacCati. saH paWati") == [[["rAmaH", "ca"], ["gacCati"]], [["saH"], ["paWati"]]]


def test_every_lesson_of_the_course_loads():
    assert problems() == []
    assert len(lessons()) >= 80
    assert [x.id for x in lessons()] == sorted(x.id for x in lessons())
    assert all(x.stage == "B" for x in lessons("B")) and lesson("A01").order == 1 and lesson("Z99") is None


@pytest.fixture
def course(tmp_path, monkeypatch):
    """A small copy of the course that a test may spoil."""
    here = tmp_path / "content" / "lessons"
    here.mkdir(parents=True)
    for name in ("syllabus.yaml", "skills.yaml", "placement.yaml", "A01.yaml", "A02.yaml", "A03.yaml"):
        shutil.copy(content_dir() / "lessons" / name, here / name)
    monkeypatch.setenv("SANSTOK_CONTENT", str(tmp_path / "content"))
    return here


def change(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    later = path.stat().st_mtime_ns + 1_000_000
    os.utime(path, ns=(later, later))


def test_a_changed_file_is_read_again_and_an_unchanged_one_is_not(course):
    before, other = lesson("A01"), lesson("A02")
    assert lesson("A01") is before
    first = before.steps[0]
    change(course / "A01.yaml", "steps:", "minutes: 99\nsteps:")
    assert lesson("A01").minutes == 99 and lesson("A01").steps[0] == first
    assert lesson("A02") is other


@pytest.mark.parametrize("spoil", ["steps: [", "id: A09\nsteps:", "steps: 5\nold:"])
def test_a_broken_lesson_is_named_and_its_last_good_version_stays(course, spoil):
    good = lesson("A02")
    change(course / "A02.yaml", "steps:" if not spoil.startswith("id") else "id: A02", spoil)
    assert lesson("A02") == good
    assert [p.file for p in problems()] == ["A02.yaml"]
    assert [x.id for x in lessons()] == ["A01", "A02", "A03"]


def test_a_lesson_broken_from_the_start_is_left_out(course):
    (course / "A03.yaml").write_text("id: A03\nsteps:\n  - kind: exercise\n    exercise: {id: A03-1, kind: fill, prompt: {hi: क, en: a}, answers: ['(क/ख'], skills: []}\n", encoding="utf-8")
    assert [x.id for x in lessons()] == ["A01", "A02"]
    [found] = problems()
    assert (found.file, found.place) == ("A03.yaml", "A03-1") and "never closed" in found.message


def test_a_mended_lesson_comes_back(course):
    change(course / "A02.yaml", "steps:", "steps: [")
    assert problems()
    change(course / "A02.yaml", "steps: [", "steps:")
    assert not problems() and lesson("A02")


@pytest.mark.parametrize(("exercise", "said"), [
    ({"kind": "choose", "options": ["क", "ख"], "answers": ["2"]}, "points to no option"),
    ({"kind": "match", "options": ["क ख"], "answers": ["0"]}, "exactly one"),
    ({"kind": "from_sanskrit", "answers": ["वह जाता है"]}, "hi: or en:"),
    ({"kind": "fill", "answers": []}, "no answers"),
])
def test_an_exercise_that_cannot_be_right_is_refused(exercise, said):
    with pytest.raises(loading.LessonError, match=said):
        loading.finish({"id": "x", "prompt": {"hi": "क", "en": "a"}, "skills": []} | exercise)


def test_a_slash_in_optional_brackets_does_not_hide_a_slip():
    assert patterns.expand("[क/ख]") == ["क", "ख", ""]

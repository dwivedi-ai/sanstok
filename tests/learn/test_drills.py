"""Practice without end: what is made must be right, wrong choices really wrong, shown mistakes really mistakes.

Every skill is tried with one seed at two levels. That the sentences are sensible was judged by reading samples, not here.
"""

import re

import pytest

from sanstok import library
from sanstok.learn import drill, find, grade, lessons, verdict, words
from sanstok.learn.drills import covered, topics
from sanstok.learn.drills import drill as make
from sanstok.learn.loading import skill_titles, syllabus
from sanstok.learn.material import levels, material
from sanstok.learn.typed import read
from sanstok.text import deva

SKILLS = [k for k in skill_titles() if covered(k)]


def sets(level):
    return [(k, make(k, 6, level, seed=7)) for k in SKILLS]


@pytest.fixture(scope="module", params=[1, 3])
def made(request):
    return [(k, x) for k, found in sets(request.param) for x in found if x.id.startswith("drill:")]


def cell(word):
    f = words.readings(read(word.strip("*")).readings[0])[0]
    return f.entry_id, f.features.case, f.features.number, f.features.person, f.features.lakara, f.features.gender


def test_every_skill_gives_practice_once_a_lesson_teaches_it():
    """Verse, style and the like have no fresh exercises yet: they come from the lessons, so they wait for them."""
    taught = {k for x in lessons() for s in x.steps if s.exercise and s.exercise.kind != "free_write" for k in s.exercise.skills}
    assert not [k for k in skill_titles() if k in taught and not make(k, 1, 5, seed=1)]


def test_there_is_always_more():
    for skill in ("case.2.s", "tense.lan.3.s", "govern.saha", "agree.adj"):
        shown = {(x.prompt.hi, x.show.slp1 if x.show else "") for _ in range(6) for x in drill(skill, 10, 3)}
        assert len(shown) >= 25, skill


def test_every_answer_of_a_made_exercise_is_right(made):
    bad = [(k, deva(a)) for k, x in made if x.kind != "choose" for a in x.answers[:12] if verdict(grade(x, deva(a.replace("_", " ")))) != "right"]
    assert len(made) > 300 and not bad


def test_choices_have_one_right_answer_and_really_wrong_others(made):
    for skill, x in ((k, x) for k, x in made if x.kind == "choose"):
        assert len(set(x.options)) == len(x.options) >= 2, skill
        assert [grade(x, str(i)).correct for i in range(len(x.options))].count(True) == len(x.answers) == 1
        if x.show and "___" in x.show.slp1:
            right = cell(x.options[int(x.answers[0])])
            assert not [o for i, o in enumerate(x.options) if str(i) not in x.answers and cell(o) == right], (skill, x.options)


def test_the_mistake_to_be_corrected_is_one(made):
    shown = [x for _, x in made if x.kind == "fix"]
    assert len(shown) > 20
    assert not [x.show.deva for x in shown if grade(x, x.show.deva).correct]


def test_a_single_form_is_asked_with_all_its_permitted_forms(made):
    for _, x in made:
        if x.kind != "type_form" or any(re.search("[ _]", a) for a in x.answers):
            continue
        first = next((r for r in words.readings(x.answers[0]) if r.score > 0.5 and (r.features.case or r.features.lakara)), None)
        if first and not first.features.krt and len(x.answers) > 1:
            assert all(verdict(grade(x, deva(w))) in ("right", "also", "other") for w in words.permitted(first.entry_id, first.features))


def test_hindi_and_english_are_both_there(made):
    for _, x in made:
        assert re.search("[\u0900-\u097f]", x.prompt.hi) and re.search("[A-Za-z]", x.prompt.en)
        assert "None" not in x.prompt.hi + x.prompt.en and "  " not in x.prompt.hi + x.prompt.en


def test_an_exercise_can_be_found_again_by_its_id():
    [x] = drill("case.2.s", 1, 1)
    assert find(x.id) == x and find("A01-1") is not None and find("drill:nothing") is None


def test_one_seed_gives_one_exercise():
    assert [x.show for x in make("case.3.s", 4, 2, seed="a")] == [x.show for x in make("case.3.s", 4, 2, seed="a")]


# ------------------------------------------------------------------ the words the sentences are built from

# The frames of a single verb do not list what every verb may take: means (2.3.18), company with saha (2.3.19) and
# place (2.3.36). The recipient of yacCati stands under its present in the lessons, but is missing among its frames.
GENERAL = {("instrument", 3), ("companion", 3), ("place", 7)}
MISSING_IN_THE_LIBRARY = {("dA.v1", "recipient", 4)}


def test_every_case_in_the_material_stands_in_a_frame_with_its_rule():
    unknown = []
    for verb in material().verbs.values():
        frames = {(f.role, c) for f in library.frames(verb.id) for c in f.cases if f.status == "rule"}
        for place in verb.places:
            for case in place.cases:
                if (place.role, case) not in frames | GENERAL and (verb.id, place.role, case) not in MISSING_IN_THE_LIBRARY:
                    unknown.append((verb.key, place.role, case))
    assert not unknown


def test_the_words_exist_and_agree_with_the_dictionary():
    m = material()
    assert all(words.entry(i) for i in [*m.nouns, *m.adjectives, *m.numerals, *(v.id for v in m.verbs.values())])
    assert all(n.genders for n in m.nouns.values())
    course = {w for plan in syllabus().values() for w in plan["words"]}
    assert set(levels()) == course
    assert len(set(m.nouns) & course) / len(m.nouns) > 0.7


def test_words_of_the_course_can_be_practised():
    """Words that the dictionary does not have yet cannot be asked; they are left out until it does."""
    asked = [w for lesson, plan in syllabus().items() if lesson[0] in "AB" for w in plan["words"] if words.entry(w)]
    assert not [w for w in asked if not make("word:" + w, 1, 2, seed=1)]


def test_every_topic_offered_has_an_exercise():
    offered = topics()
    assert len(offered) > 150 and "write.story" not in offered
    assert not [skill for skill in offered if not drill(skill, 1)]

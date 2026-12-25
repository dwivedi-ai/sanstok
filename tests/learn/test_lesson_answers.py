"""Every answer listed in every lesson is accepted, and what a `fix` exercise shows as wrong is not.

Begun by the writer of lessons A and B as a script. Lessons that are being written join by themselves. Also: each
listed answer with one word put in another case, number or person must not pass, unless the lesson lists that too.
"""

import random

import pytest
from making import in_use

from sanstok.contracts import Features
from sanstok.learn import exercise, grade, lessons, placement, verdict, words
from sanstok.learn.placement import grade_item
from sanstok.learn.loading import raw, slp1
from sanstok.learn.patterns import expand
from sanstok.text import deva

LESSONS = lessons()


def exercises(lesson):
    return [s.exercise for s in lesson.steps if s.exercise and s.exercise.kind != "free_write"]


def typed(ex, answer):
    if ex.kind == "from_sanskrit":
        return answer.split(":", 1)[1]
    return answer if ex.kind == "choose" else deva(answer.replace("_", " "))


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda x: x.id)
def test_every_listed_answer_is_right(lesson):
    refused = []
    for ex in exercises(lesson):
        if ex.kind == "match":
            refused += [] if grade(ex, ex.answers).correct else [ex.id]
        else:
            refused += [(ex.id, typed(ex, a)) for a in ex.answers if verdict(grade(ex, typed(ex, a))) != "right"]
    assert not refused


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda x: x.id)
def test_the_mistake_shown_is_not_accepted(lesson):
    assert not [ex.id for ex in exercises(lesson) if ex.kind == "fix" and ex.show and grade(ex, ex.show.deva).correct]


# These pass although not listed, and rightly: the rule books give both cases for them.
BOTH_CASES = {("nagaram", "nagare")}


def _another_form(rng, word):
    found = words.readings(word)
    if not found or found[0].score <= 0.5:
        return None
    f = found[0].features
    if f.case:
        change = {"case": rng.randint(1, 7), "number": rng.choice((1, 3))}
    elif f.lakara:
        change = {"person": rng.randint(1, 3), "number": rng.randint(1, 3)}
    else:
        return None
    same = f.model_copy(update={"pada": None})
    made = words.permitted(found[0].entry_id, Features.model_validate(same.model_dump() | change))
    return made[0] if made and made[0] not in words.permitted(found[0].entry_id, same) else None


def test_another_ending_is_not_accepted():
    rng, tried, passed = random.Random(20), 0, []
    for ex in (e for lesson in LESSONS for e in exercises(lesson) if e.kind in ("to_sanskrit", "fill", "type_form", "fix")):
        said = ex.answers[0].replace("_", " ").replace(".", " ").split()
        i = rng.randrange(len(said))
        new = _another_form(rng, said[i])
        if new is None or (said[i], new) in BOTH_CASES:
            continue
        tried += 1
        answer = deva(" ".join([*said[:i], new, *said[i + 1 :]]))
        if verdict(grade(ex, answer)) in ("also", "other"):
            passed.append((ex.id, answer))
    assert tried > 300
    assert len(passed) <= tried * 0.01, passed


# ------------------------------------------------------------------ the placement check

@pytest.mark.parametrize("item", raw("placement.yaml")["items"], ids=lambda i: i["id"])
def test_placement_answers(item):
    ex = next(i.exercise for i in placement().items if i.exercise.id == item["id"])
    if ex.kind == "free_write":
        return
    for answer in ex.answers:
        assert verdict(grade_item(item["id"], typed(ex, answer))) == "right", answer
    for pattern in item.get("retry", []):
        for answer in expand(pattern):
            graded = grade_item(item["id"], answer.replace("_", " "))
            assert graded.close and not graded.correct and graded.message.en == item["ask"]["en"], slp1(answer)


# ------------------------------------------------------------------ answers a learner might really give

IN_USE = [(case["id"], group, answer) for case in in_use() for group in ("sure", "accepted", "refused") for answer in case.get(group, [])]


@pytest.mark.parametrize(("exercise_id", "group", "answer"), IN_USE, ids=[f"{i}: {a}" for i, _, a in IN_USE])
def test_answers_sorted_by_hand(exercise_id, group, answer):
    graded = grade(exercise(exercise_id), answer)
    allowed = {"sure": {"right", "also", "other"}, "accepted": {"right", "also", "other", "unsure"}, "refused": {"close", "wrong"}}
    assert verdict(graded) in allowed[group], graded.message.en


@pytest.mark.parametrize(("exercise_id", "answer", "told"), [
    ("A03-10", "बालकः पठामि। अहं पश्यामि", "he, she, they"),           # not "in the one who reads"
    ("A14-7", "द्वौ सैनिकौ चलन्ति", "for more than two; here it is two"),       # not "while doing"
    ("A09-9", "त्वं कुत्र वससि? अहम् अत्र एव नगरम् वसामि।", "where or when"),    # not "for two": nagare is also "two towns"
    ("A09-9", "त्वं कुत्र वससि? अहम् अत्र एव नगर वसामि।", "needs an ending"),
    ("A05-9", "एषा बालिका मम मित्रेण अस्ति", "nominative"),              # a neuter word looks the same as object
    ("A16-9", "अहं कलमेन पत्रेण लिखामि", "accusative"),
    ("C21-9", "सम्राजे पुत्रः वनं गच्छति", "genitive"),                  # not "kings, more than two"
    ("D09-8", "पठेः", "more than two"),                              # which ending, and not only "another"
    ("E10-7", "यथा मेघान् विना न वृष्टिः तथा श्रमं विना न विद्या", "change the number"),      # not "joined wrongly from meghAt"
    ("B20-8", "नदीसमीपे मम गृहम् अस्ति", "compound"),
])
def test_the_message_fits_the_sentence(exercise_id, answer, told):
    assert told in grade(exercise(exercise_id), answer).message.en


@pytest.mark.parametrize(("item", "answer", "expected", "told"), [
    ("P-3", "ये पुष्प सुन्दर", "wrong", "needs an ending"),            # Hindi with Sanskrit words is not left to the learner to judge
    ("P-4", "रामः लक्ष्मण सह वनं गच्छति", "close", "needs an ending"),
    ("P-4", "रामः सलक्ष्मणः वनं गच्छति", "unsure", "another word"),      # one word for two of ours
    ("P-8", "राजाज्ञया मन्त्री आगच्छत्", "unsure", "compound"),
    ("P-9", "pata nahin", "unsure", "cannot be sure"),
])
def test_the_first_check_is_fair_to_a_beginner_and_to_someone_advanced(item, answer, expected, told):
    graded = grade_item(item, answer)
    assert verdict(graded) == expected and told in graded.message.en
    assert "no mistake of grammar" not in graded.message.en or item != "P-9"

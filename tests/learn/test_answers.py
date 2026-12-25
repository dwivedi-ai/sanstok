"""Never call something correct wrong, never call something wrong right: 682 answers sorted by hand.

answers.yaml was used while the grader was written, so it shows only that nothing has come back. answers_unseen.yaml
was written afterwards. Its first run, before anything was repaired, on 216 answers:

    listed answers in another order, script, spelling or sandhi   79: 78 right, 1 "cannot tell"
    correct, not listed                                           34: 28 accepted or "cannot tell", 6 called close
    wrong                                                        103: 101 not accepted, 2 accepted

Of the six, two differed in number from what was asked and were taken out as unfairly sorted; of the two, both turned
out to be permitted (sundarA by the form engine, sundari asti by 6.1.127) and were moved. That leaves 4 false "wrong"
in 113 and no false "right" in 101 at first sight. All are repaired, so this set is a seen one now as well.
Changing endings in listed answers (test_lesson_answers.py) did find false "right" ones, and lesson E06 a false "wrong"
one; the last three cases of answers_unseen.yaml come from there.

Not covered: whether the sorting itself is right, which one person did; whole paragraphs; verse.
"""

import sys
from types import SimpleNamespace

import pytest
from making import exercise, sorted_answers

from sanstok.contracts import Bi, Diagnostic, sa
from sanstok.learn import find, grade, grading, settle, verdict
from sanstok.learn.typed import read

ALLOWED = {
    "right": {"right"},
    "correct": {"right", "also", "other", "unsure"},
    "wrong": {"close", "wrong", "unsure"},
}
CASES = [(ex, group, answer) for name in ("answers.yaml", "answers_unseen.yaml") for ex, group, answer in sorted_answers(name)]


@pytest.mark.parametrize(("ex", "group", "answer"), CASES, ids=[f"{e.id}: {a}" for e, _, a in CASES])
def test_sorted_answers(ex, group, answer):
    if ex.kind == "from_sanskrit" and group == "right":
        assert verdict(grade(ex, answer)) in {"right", "unsure"}      # another word for "student" cannot be known to fit
        return
    graded = grade(ex, answer)
    assert verdict(graded) in ALLOWED[group], graded.message.en
    assert graded.correct == (verdict(graded) in {"right", "also", "other"})


def test_most_answers_get_a_clear_verdict():
    """"We cannot tell" is honest, but a grader that always says it would be useless."""
    clear = {"correct": {"right", "also", "other"}, "wrong": {"close", "wrong"}}
    for group, enough in (("correct", 0.6), ("wrong", 0.9)):
        found = [verdict(grade(ex, a)) in clear[group] for ex, g, a in CASES if g == group and ex.kind != "from_sanskrit"]
        assert sum(found) / len(found) >= enough


GOAL = exercise("goal", answers=["बालकः (विद्यालयं/विद्यालयाय) गच्छति"], skills=["govern.gam"])


@pytest.mark.parametrize(("answer", "code", "named"), [
    ("बालक विद्यालयं गच्छति", "visarga", "visarga"),
    ("बालकः विद्यालय गच्छति", "final-m", "final"),
    ("बालकः विद्यालयं गच्छन्ति", "number", "number"),
    ("बालकः विद्यालयेन गच्छति", "case", "ending changes"),
    ("बालकः विद्यालयं गच्छामि", "person", "doer"),
    ("बालकः विध्यालयं गच्छति", "breath", "consonant"),
    ("बालकः विद्यालयं गच्छती", "length", "vowel"),
])
def test_the_slip_is_named(answer, code, named):
    graded = grade(GOAL, answer)
    assert graded.close and named in graded.message.en
    assert any(code in d.code for d in graded.diagnostics)
    assert graded.expected and graded.message.hi


def test_messages_do_not_praise_or_shout():
    for ex, _, answer in CASES[::5]:
        said = grade(ex, answer).message
        assert said.hi and said.en
        assert "!" not in said.hi + said.en and not any(w in said.en.lower() for w in ("great", "excellent", "well done", "oops"))


def test_an_unlisted_answer_is_shown_beside_ours_and_settled_by_the_learner():
    graded = grade(GOAL, "माणवकः विद्यालयं गच्छति")
    assert verdict(graded) == "unsure" and not graded.close and graded.expected
    assert "wrong" not in graded.message.en.lower()
    assert settle(graded, True).correct
    assert verdict(settle(graded, False)) in {"close", "wrong"}


@pytest.mark.parametrize("answer", ["", "   ", "।", "???", "12", "\u200d", "a" * 5000, "क" * 3000, "बालकः " * 300, "<b>x</b>", "🙂", "o'x \\ \" %s {}"])
def test_nothing_typed_breaks_it(answer):
    for ex in (GOAL, exercise("f", "fill", ["कथां"], ["case.2.s"], show="बालिका ___ पठति।"), exercise("m", "from_sanskrit", ["hi:वह"], show="सः"),
               exercise("c", "choose", ["0"], options=["**सः**", "**सा**"])):
        assert not grade(ex, answer).correct


def test_choices_by_number_or_text_in_either_language():
    ex = exercise("c", "choose", ["1"], options=["एक · one", "दो · two", "**त्रयः**"])
    assert grade(ex, "1").correct and grade(ex, "दो").correct and grade(ex, "two").correct and grade(ex, "दो · two").correct
    assert not grade(ex, "0").correct and not grade(ex, "one").correct and not grade(ex, "त्रयः").correct


def test_pairs():
    ex = exercise("m", "match", ["0", "1", "2"], options=["सः | वह", "अहम् | मैं", "त्वम् | तुम"])
    assert grade(ex, ["0", "1", "2"]).correct
    assert grade(ex, "सः|वह\nअहम्|मैं\nत्वम्|तुम").correct
    assert not grade(ex, "सः|मैं\nअहम्|वह\nत्वम्|तुम").correct


FREE = exercise("w", "free_write")


def test_free_writing_is_kept_but_not_judged_without_a_checker(monkeypatch):
    monkeypatch.setitem(sys.modules, "sanstok.checker", None)
    graded = grade(FREE, "अहं गृहं गच्छामि।")
    assert verdict(graded) == "unchecked" and not graded.correct and "not been checked" in graded.message.en


def test_the_checker_is_used_when_there_is_one(monkeypatch):
    said = Bi(hi="लक्ष्य देखिए।", en="Look at the goal.")
    wrong = Diagnostic(code="case.goal", level="error", start=4, end=8, title=said, hints=[], explain=said, rules=[], confidence=0.95)
    asked = []

    def check(text):
        asked.append(text)
        return SimpleNamespace(ok="गृहे" not in text, summary=said, understood=1.0, diagnostics=[wrong] if "गृहे" in text else [])
    monkeypatch.setattr(grading, "checker", check)
    graded = grade(FREE, "अहं गृहे गच्छामि।")
    assert asked == ["अहं गृहे गच्छामि।"] and graded.diagnostics == [wrong] and not graded.correct
    # a sentence unlike ours: with an error it is wrong, without one the learner is told that its grammar holds
    ours = exercise("g", answers=["बालकः गृहं गच्छति"])
    assert verdict(grade(ours, "माणवकः गृहे गच्छति च पठति च")) == "wrong"
    held = grade(ours, "माणवकः गृहं गच्छति")
    assert verdict(held) == "unsure" and "grammar" in held.message.en.lower()


@pytest.mark.parametrize(("text", "expected"), [("hello", "unchecked"), ("मेरा नाम अनिता है", "unchecked"), ("मम नाम अनिता। अहं देहल्यां वसामि।", "right"),
                                              ("अहं गच्छति hello", "wrong")])
def test_free_writing_in_another_language_is_not_called_right(text, expected):
    assert verdict(grade(FREE, text)) == expected


def test_a_failing_checker_does_no_harm(monkeypatch):
    def broken(text):
        raise RuntimeError(text)
    monkeypatch.setattr(grading, "checker", broken)
    assert verdict(grade(FREE, "अहं गृहं गच्छामि।")) == "unchecked"


def test_every_graded_answer_carries_its_verdict():
    """Screens read `Graded.verdict`; it must never be empty nor disagree with `verdict()`."""
    seen = set()
    for ex, _, answer in [*CASES[::9], (GOAL, "", ""), (GOAL, "", "माणवकः विद्यालयं गच्छति")]:
        graded = grade(ex, answer)
        assert graded.verdict and graded.verdict == verdict(graded), answer
        seen.add(graded.verdict)
        if graded.verdict == "unsure":
            assert settle(graded, True).verdict == "right" and settle(graded, False).verdict == "wrong"
    assert {"right", "close", "unsure", "empty"} <= seen


@pytest.mark.parametrize("name, unused", [("A01-6", "अहम्"), ("A15-7", "स्तः"), ("C13-7", "अस्ति"), ("E16-8", "अस्ति")])
def test_ordering_asks_for_every_word(name, unused):
    """The shorter sentence is correct Sanskrit, so it is not called wrong; but the exercise gave that word to be placed."""
    ex = find(name)
    whole = [sa(w).deva for w in ex.answers[0].replace("_", " ").split()]
    assert unused in whole
    for answer in (" ".join(w for w in whole if w != unused), [w for w in whole if w != unused]):
        graded = grade(ex, answer)
        assert graded.verdict == "close" and unused in graded.message.hi and unused in graded.message.en
    assert grade(ex, " ".join(whole)).verdict == "right"


@pytest.mark.parametrize(("typed", "meant"), [("Adya", "adya"), ("Etat jalam asti.", "etat jalam asti"), ("BALAKAH GACCHATI", "balakah gacchati")])
def test_the_capital_of_a_keyboard_is_no_long_vowel(typed, meant):
    assert set(read(meant).readings) <= set(read(typed).readings) and read(typed).plain
    assert read("A").readings == ["A"]             # one letter alone is taken as typed


def test_compared_with_the_nearest_of_our_answers():
    """liKAmi beside vayam is a wrong number; compared with the first answer it was called a wrong tense."""
    one = find("D19-11")
    assert verdict(grade(one, "यदि वयम् अद्य न लिखामः तर्हि श्वः कः स्मरिष्यति")) == "right"
    graded = grade(one, "यदि वयम् अद्य न लिखामि तर्हि श्वः कः स्मरिष्यति")
    assert verdict(graded) == "close" and "number" in graded.message.en


@pytest.mark.parametrize(("id", "answer"), [("A15-10", "किं तव कलमः अस्ति? आम्, अस्ति।"), ("B23-9", "श्रान्तोऽहम् अतः कार्यालयं न गतः")])
def test_shorter_ways_to_say_it(id, answer):
    assert verdict(grade(find(id), answer)) == "right"

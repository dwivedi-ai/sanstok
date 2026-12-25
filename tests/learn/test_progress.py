"""What is remembered of the learner, and when things come back.

The numbers of the scheme are choices made from the evidence in the notes, not findings; tested is that they behave.
"""

import json
import logging
import os
import random
from datetime import date, timedelta

import pytest
from making import exercise

from sanstok.contracts import Bi, Diagnostic, Fix, Graded, RuleRef, sa
from sanstok.learn import (
    begin_at, complete, drill, due_cards, grade, journal, known_words, lesson, next_lesson, placement, progress, record, record_answer, record_mistake, review, save_word,
    schedule, settle, skills, suggest,
)
from sanstok.learn.schedule import Timing, after, new

DAY = date(2027, 1, 4)
SAY = Bi(hi="क", en="a")
RIGHT, CLOSE, WRONG = Graded(correct=True, message=SAY), Graded(correct=False, close=True, message=SAY), Graded(correct=False, message=SAY)


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    class Clock:
        now = DAY

        def forward(self, days=1):
            self.now += timedelta(days=days)
    found = Clock()
    monkeypatch.setattr(record, "today", lambda: found.now)
    return found


# ------------------------------------------------------------------ the intervals

def run(*verdicts, timing=None, helped=False):
    """Answer always on the day it is due; returns the gaps."""
    timing, gaps = timing or new(DAY), []
    for v in verdicts:
        timing = after(timing, v, timing.due, helped)
        gaps.append((timing.due - timing.last).days)
    return gaps, timing


def test_gaps_grow_while_it_goes_well():
    gaps, _ = run(*["right"] * 6)
    assert gaps[0] == schedule.SECOND and all(1.8 <= b / a <= 2.8 for a, b in zip(gaps, gaps[1:], strict=False))
    assert max(run(*["right"] * 20)[0]) == schedule.LONGEST


def test_a_lapse_comes_back_tomorrow_but_not_to_the_very_start():
    _, timing = run(*["right"] * 5)
    reached = timing.interval
    gaps, timing = run("wrong", "right", "right", timing=timing)
    assert gaps[0] == 1 and timing.lapses == 1
    assert schedule.SECOND < gaps[1] < reached / 2 and gaps[2] > gaps[1]
    assert timing.ease < run(*["right"] * 7)[1].ease


@pytest.mark.parametrize("how", [{"verdict": "close"}, {"verdict": "other"}, {"verdict": "right", "helped": True}])
def test_a_small_slip_or_a_hint_repeats_the_gap(how):
    _, timing = run(*["right"] * 4)
    assert after(timing, how["verdict"], timing.due, how.get("helped", False)).interval == timing.interval


def test_not_knowing_leaves_everything_as_it_was():
    _, timing = run("right")
    assert all(after(timing, v, timing.due) == timing for v in schedule.IGNORED)


def test_early_counts_less_and_late_counts_more():
    timing = Timing(due=DAY, interval=10, last=DAY - timedelta(days=10), seen=4)
    on_time = after(timing, "right", DAY).interval
    assert after(timing, "right", DAY - timedelta(days=8)).interval == 10
    assert on_time < after(timing, "right", DAY + timedelta(days=10)).interval < on_time * 2


def test_many_failures_do_not_stop_a_card():
    gaps, timing = run(*["wrong"] * 12, "right", "right")
    assert timing.ease == schedule.HARDEST + schedule.EASE_RIGHT * 2 and gaps[-1] > gaps[-2]


# ------------------------------------------------------------------ cards

def test_a_lesson_brings_its_words_and_skills_back_from_tomorrow(clock):
    complete("A02")
    assert due_cards() == []
    clock.forward()
    cards = due_cards()
    assert 0 < len(cards) <= schedule.FILL
    assert {c.origin for c in cards} == {"lesson"} and all(c.exercise.answers for c in cards)
    assert [c.exercise.prompt for c in due_cards()] == [c.exercise.prompt for c in cards]
    assert len(due_cards(3)) == 3 and progress().due == len(cards)


def test_a_reviewed_card_waits_and_comes_back_with_another_exercise(clock):
    save_word("gfha.n")
    clock.forward()
    [card] = due_cards()
    said = review(card.id, RIGHT)
    assert said.due == (clock.now + timedelta(days=3)).isoformat() and due_cards() == []
    clock.forward(3)
    [again] = due_cards()
    assert again.id == card.id and again.exercise.prompt != card.exercise.prompt
    assert review("word:nothing", RIGHT) is None


def test_a_word_can_be_dropped_and_an_unknown_one_is_refused(clock):
    save_word("gfha.n")
    save_word("gfha.n", drop=True)
    clock.forward()
    assert due_cards() == []
    with pytest.raises(KeyError):
        save_word("no-such-word.n")


def test_two_weeks_away_bury_nobody(clock):
    """A lesson every other day for three months, 85 of 100 answers right, a break of two weeks: no day asks for more
    than the limit, and three weeks later the pile is nearly gone (36 to 52 of about 300 cards with five other learners)."""
    rng, sizes = random.Random(4), []

    def one_day(learning):
        if learning and clock.now.toordinal() % 2 and (following := next_lesson()):
            complete(following)
        cards = due_cards()
        sizes.append(len(cards))
        for card in cards:
            review(card.id, RIGHT if rng.random() < 0.85 else WRONG)
        assert due_cards() == [] or len(cards) + len(due_cards()) <= schedule.DAILY
        clock.forward()

    for _ in range(90):
        one_day(learning=True)
    assert len(progress().lessons_done) > 40
    clock.forward(14)
    waiting = lambda: sum(c.timing.due <= clock.now for c in record.state().cards.values())  # noqa: E731
    pile = waiting()
    assert pile > 5 * schedule.DAILY
    for _ in range(21):
        one_day(learning=False)
    assert max(sizes) <= schedule.DAILY
    assert min(sizes[-7:]) < schedule.DAILY and waiting() < pile / 4


# ------------------------------------------------------------------ mistakes

def goal_mistake():
    wrong, right = "बालकः विद्यालये गच्छति।", "बालकः विद्यालयं गच्छति।"
    return wrong, right, Diagnostic(code="case.goal", level="error", start=7, end=16, title=SAY, hints=[], explain=SAY, rules=[RuleRef(id="case.goal")],
                                    fixes=[Fix(label=SAY, result=right, edits=[])], confidence=1.0)


def test_a_mistake_returns_first_as_the_same_pattern_in_a_new_sentence(clock):
    wrong, _, diagnostic = goal_mistake()
    record_mistake(diagnostic, wrong)
    assert due_cards() == []
    clock.forward()
    [card] = due_cards()
    assert card.origin == "mistake" and "govern.gam" in card.exercise.skills
    assert not card.exercise.show or card.exercise.show.slp1 != sa("bAlakaH vidyAlaye gacCati").slp1


def test_after_a_week_or_more_the_own_sentence_may_return(clock):
    wrong, right, _ = goal_mistake()
    record.add("mistake", skill="govern.gam", sentence=wrong, right=right)
    own_at = []
    for _ in range(5):
        while not (cards := due_cards()):
            clock.forward()
        shown = cards[0].exercise
        if shown.kind == "fix" and shown.show.slp1.startswith("bAlakaH vidyAlaye"):
            own_at.append((clock.now - DAY).days)
            assert grade(shown, right).correct and not grade(shown, wrong).correct
        review(cards[0].id, RIGHT)
    assert own_at and own_at[0] >= 7


def test_the_same_mistake_again_is_a_lapse_not_a_second_card(clock):
    wrong, right, diagnostic = goal_mistake()
    record_mistake(diagnostic, wrong)
    clock.forward()
    review(due_cards()[0].id, RIGHT)
    record_mistake(diagnostic, wrong)
    clock.forward()
    [card] = due_cards()
    assert card.lapses == 1


def test_a_wrong_answer_in_an_exercise_brings_its_skill_back(clock):
    ex = exercise("g", answers=["बालकः विद्यालयं गच्छति"], skills=["govern.gam", "case.2.s"])
    record_answer(ex, WRONG)
    clock.forward()
    assert [c.id for c in due_cards()] == ["mistake:govern.gam"]


# ------------------------------------------------------------------ strengths

def strength(skill):
    return next((s.strength for s in skills() if s.id == skill), 0.0)


EX = exercise("s", answers=["बालकः"], skills=["case.1.s", "word:bAlaka.n"])


def test_strength_grows_with_practice_and_fades_without(clock):
    seen = []
    for _ in range(5):
        record_answer(EX, RIGHT)
        seen.append(strength("case.1.s"))
        clock.forward(2)
    assert seen == sorted(seen) and seen[0] <= 0.5 < seen[-1] <= 1
    high = strength("case.1.s")
    clock.forward(60)
    assert 0 < strength("case.1.s") < high / 2


def test_help_choosing_and_slips_count_less():
    def after_three(graded, help=0, kind="type_form"):
        skill = f"case.{len(tried) + 1}.s"
        tried.append(skill)
        ex = exercise(skill, kind, ["0"] if kind == "choose" else ["बालकः"], [skill], options=["क", "ख"])
        for _ in range(3):
            record_answer(ex, graded, help)
        return strength(skill)
    tried = []
    alone, helped, chosen, close, wrong = after_three(RIGHT), after_three(RIGHT, 1), after_three(RIGHT, kind="choose"), after_three(CLOSE), after_three(WRONG)
    assert alone > helped > wrong and alone > chosen > wrong and alone > close > wrong == 0


def test_a_word_is_known_once_written_without_help(clock):
    record_answer(EX, RIGHT, help=1)
    assert known_words() == set()
    record_answer(EX, RIGHT)
    record_answer(EX, RIGHT)
    assert known_words() == {"bAlaka.n"} and progress().words_known == 1
    clock.forward(400)
    assert known_words() == set()


def test_an_undecided_answer_counts_only_when_settled():
    graded = grade(exercise("g", answers=["बालकः विद्यालयं गच्छति"]), "माणवकः विद्यालयं गच्छति")
    record_answer(EX, graded)
    assert skills() == []
    record_answer(EX, settle(graded, True))
    assert strength("case.1.s") > 0


# ------------------------------------------------------------------ the way through the course

def test_next_lesson_and_stage():
    assert (next_lesson(), progress().stage, progress().lessons_done) == ("A01", "A", [])
    complete("A01")
    complete("A01")
    assert (next_lesson(), progress().lessons_done) == ("A02", ["A01"])
    begin_at("B05")
    assert next_lesson() == "B05" and progress().stage == "B" and progress().samples == []
    with pytest.raises(KeyError):
        complete("Z01")


def test_drill_uses_words_already_met():
    complete("A02")
    assert len(drill("case.1.s", 5)) == 5 and set(lesson("A02").words) <= set(record.state().met)


def test_placement_points_to_a_lesson_and_says_why():
    ids = [i.exercise.id for i in placement().items if i.scored]
    assert len(ids) == 12 and placement().intro.hi and len(placement().levels) >= 3
    nothing, everything = suggest({}), suggest(dict.fromkeys(ids, True))
    assert nothing.lesson < everything.lesson and nothing.lesson[0] == "A"
    assert "0" in nothing.reason.en and nothing.lesson in nothing.reason.hi
    assert suggest(dict.fromkeys(ids, True), level=len(placement().levels) - 1).lesson == nothing.lesson
    some = [suggest(dict.fromkeys(ids[:n], True)).lesson for n in range(13)]
    assert some == sorted(some) and all(lesson(x) for x in some)


# ------------------------------------------------------------------ the journal

def test_the_journal_is_plain_append_only_and_private(own_folder):
    complete("A01")
    [path] = journal.files()
    before = path.read_bytes()
    save_word("gfha.n")
    assert path.is_relative_to(own_folder) and path.read_bytes().startswith(before) and path.stat().st_mode & 0o077 == 0
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert [x["do"] for x in lines] == ["lesson", "word"] and lines[0]["at"].startswith("2027-01-04")


def test_nothing_is_written_before_the_learner_does_something(own_folder):
    progress(), due_cards(), next_lesson(), drill("case.1.s", 2, 1)
    assert not own_folder.exists() or not list(own_folder.rglob("*.*"))


def test_a_line_cut_short_by_a_crash_loses_only_itself():
    complete("A01")
    complete("A02")
    [path] = journal.files()
    path.write_bytes(path.read_bytes()[:-20])
    assert progress().lessons_done == ["A01"]
    complete("A03")
    assert progress().lessons_done == ["A01", "A03"] and record.state().unreadable == 1


def test_a_full_disk_says_so_and_leaves_no_half_line(monkeypatch):
    complete("A01")
    [path] = journal.files()
    before, real = path.read_bytes(), os.write
    with monkeypatch.context() as patch, pytest.raises(journal.NotWritten):
        patch.setattr(journal.os, "write", lambda handle, line: real(handle, line[:9]))      # so a disk behaves as it fills up
        complete("A02")
    assert path.read_bytes() == before and progress().lessons_done == ["A01"]


@pytest.mark.parametrize("line", ["", "not json", "[]", "5", "{}", '{"at": "2027-01-04T10:00:00"}', '{"at": "yesterday", "do": "lesson", "lesson": "A05"}',
                                  '{"at": "2027-01-04T10:00:00", "do": "lesson"}', '{"at": "2027-01-04T10:00:00", "do": "lesson", "lesson": 5}',
                                  '{"at": "2027-01-04T10:00:00", "do": "placement", "start": 3}', '{"at": "2027-01-04T10:00:00", "do": "dance", "x": 1}',
                                  '{"at": "2027-01-04T10:00:00", "do": "review", "card": ["x"], "verdict": "right"}',
                                  '{"at": "2027-01-04T10:00:00", "do": "answer", "verdict": "right", "skills": 7}'])
def test_hand_edits_do_no_harm(line, clock):
    complete("A01")
    [path] = journal.files()
    path.write_text(line + "\n" + path.read_text(encoding="utf-8") + "\r\n" + line + "\n", encoding="utf-8")
    assert progress().lessons_done == ["A01"] and next_lesson() == "A02"
    clock.forward()
    assert due_cards()


def test_a_lesson_taken_out_by_hand_is_undone():
    complete("A01")
    complete("A02")
    [path] = journal.files()
    path.write_text(path.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    assert next_lesson() == "A02"


def test_nothing_the_learner_wrote_reaches_the_log(caplog):
    secret = "गोपनीयम्"
    with caplog.at_level(logging.DEBUG):
        wrong, _, diagnostic = goal_mistake()
        record_mistake(diagnostic, f"{secret} {wrong}")
        grade(EX, secret)
        [path] = journal.files()
        path.write_text(path.read_text(encoding="utf-8")[:-9] + "\n" + secret + "\n", encoding="utf-8")
        progress()
    assert "could not be read" in caplog.text
    assert secret not in caplog.text and str(path) not in caplog.text


# ------------------------------------------------------------------ words the learner saves

def test_a_saved_word_comes_tomorrow_however_long_the_queue(clock):
    for lesson_id in ("A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08"):
        complete(lesson_id)
    waiting = [c.skill for c in record.state().cards.values() if c.skill.startswith("word:")][-1]
    clock.forward(10)
    save_word("vivAha.n")
    save_word(waiting[5:])                         # a word of a lesson, still at the end of the queue
    assert not {"word:vivAha.n", waiting} & {c.id for c in due_cards()}
    clock.forward()
    first = [c.id for c in due_cards()]
    assert set(first[:2]) == {"word:vivAha.n", waiting} and len(first) <= schedule.DAILY


def test_a_saved_word_can_always_be_asked(clock):
    """Also one whose meaning opens with a bracket, or has no Hindi yet: a card nobody can show would wait for ever."""
    for entry_id in ("varam.ind", "preNKolay.v10", "munideva.name"):
        save_word(entry_id)
    clock.forward()
    assert len(due_cards()) == progress().due == 3


def test_every_weak_spot_shown_can_be_practised():
    """Writing a story counts, but a page of weak spots leads to exercises, and there are none for it."""
    record.add("answer", exercise="x", kind="free_write", verdict="right", skills=["write.story", "case.1.s"])
    found = [s.id for s in progress().skills]
    assert found == ["case.1.s"] and drill(found[0], 1)

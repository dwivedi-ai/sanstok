"""Lessons, marking, practice, review and progress.

    lessons(), lesson(id), problems()                the course, read from content/lessons
    grade(exercise, answer, lang)                    mark one answer; `verdict` tells the outcomes apart
    settle(graded, same)                             the learner decides where we could not
    drill(skill, n, level), find(id)                 fresh exercises, and any exercise by its id
    topics()                                         the skills there are exercises for
    due_cards(n), review(card_id, graded, help)      what comes back today
    record_answer, record_mistake, save_word         what feeds the strengths and the cards
    complete(lesson_id), progress(), next_lesson()   how far the learner is
    placement(), grade_item, suggest, begin_at       where to begin

Everything the learner does is kept in their own folder, in plain lines of text (see `journal`).
"""

from .drills import covered, find, topics
from .grading import Verdict, grade, settle, verdict
from .loading import exercise, lesson, lessons, problems, stages, syllabus
from .placement import Item, Placement, Suggestion, begin_at, grade_item, placement, suggest
from .progress import complete, drill, due_cards, known_words, next_lesson, progress, record_answer, record_mistake, review, save_word, skills

__all__ = [
    "Item", "Placement", "Suggestion", "Verdict", "begin_at", "complete", "covered", "drill", "due_cards", "exercise", "find", "grade", "grade_item",
    "known_words", "lesson", "lessons",
    "next_lesson", "placement", "problems", "progress", "record_answer", "record_mistake", "review", "save_word", "settle", "skills", "stages",
    "suggest", "syllabus", "topics", "verdict",
]

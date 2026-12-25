"""Small helpers shared by the tests of sanstok.learn."""

from pathlib import Path

import yaml

from sanstok.contracts import Exercise
from sanstok.learn.loading import finish

HERE = Path(__file__).parent


def exercise(id="x", kind="to_sanskrit", answers=(), skills=(), **more) -> Exercise:
    """An exercise written as in the lessons, with answer patterns."""
    raw = {"id": id, "kind": kind, "prompt": {"hi": "क", "en": "a"}, "answers": list(answers), "skills": list(skills)}
    return Exercise.model_validate(finish(raw | more))


def sorted_answers(name: str):
    """(exercise, group, answer) for every line of one of the hand-sorted files."""
    for case in yaml.safe_load((HERE / name).read_text(encoding="utf-8")):
        ex = exercise(case["id"], case["kind"], case["answers"], case["skills"], show=case.get("show"), options=case.get("options", []))
        for group in ("right", "correct", "wrong"):
            for answer in case.get(group, []):
                yield ex, group, answer


def in_use() -> list[dict]:
    """Answers to exercises of the lessons, sorted by hand (answers_in_lessons.yaml)."""
    return yaml.safe_load((HERE / "answers_in_lessons.yaml").read_text(encoding="utf-8"))

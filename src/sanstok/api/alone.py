"""Alone mode: a timed piece written without help. Refusing help while it runs, and marking it afterwards."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

from starlette.concurrency import run_in_threadpool

from .errors import ApiError, note
from .parts import part

log = logging.getLogger("sanstok.api")
writing, checker = part("writing"), part("checker")
LEFT_OPEN = timedelta(minutes=10)                  # after its time a piece nobody ended is closed


async def refuse_help() -> None:
    if await run_in_threadpool(writing.running_sample):
        raise ApiError(423, "alone.running", "अभी आप अकेले लिख रहे हैं, इसलिए मदद बंद है। समय पूरा होने पर या रोकने पर जाँच होगी।",
                       "You are writing alone now, so help is off. The check comes when the time is up or you stop.")


def end(piece_id: str, text: str | None) -> Any:
    """Stop the clock and mark the piece. The last text is kept even if the clock had already stopped."""
    already = writing.get_sample(piece_id).ended
    sample = writing.end_sample(piece_id, text)
    if already and text is not None and not _is_kept(piece_id, text):
        writing.save(writing.get(piece_id).model_copy(update={"text": text}))
    return mark(sample)


def _is_kept(piece_id: str, text: str) -> bool:
    """The same `end` sent twice must not put its text over what was written after the first."""
    return any(writing.get(piece_id, v.version).text == text for v in writing.history(piece_id))


def mark(sample: Any) -> Any:
    """Add accuracy and range. If the checker cannot do it now, the piece stays without them and is tried again later."""
    if sample.accuracy is not None or not sample.words:
        return sample
    try:
        score = checker.check(writing.measured_text(sample)).score
        return writing.score_sample(sample.piece_id, score.accuracy, score.range)
    except Exception as problem:
        note(problem)
        return sample


def all_samples() -> list[Any]:
    """Every timed piece, oldest first. Closes those left open and marks those that could not be marked before."""
    now = datetime.now().astimezone()
    finished = {s.piece_id for s in writing.samples()}
    for piece in writing.list_pieces("sample"):
        if piece.id in finished:
            continue
        try:
            sample = writing.get_sample(piece.id)
            if now > datetime.fromisoformat(sample.started) + timedelta(minutes=sample.minutes) + LEFT_OPEN:
                writing.end_sample(piece.id)
        except Exception as problem:
            note(problem)
    return [mark(s) for s in writing.samples()]

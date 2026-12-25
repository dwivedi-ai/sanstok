"""Timed samples: the "Alone" mode. The person writes for a fixed time without help, so that their own
progress can be seen. The program only measures time and words here; the checker adds accuracy and range."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from pydantic import BaseModel, ValidationError, field_validator

from ..contracts import Piece
from . import store
from .errors import NotFound
from .latin import count_words

MINUTES = 15
_GRACE = timedelta(seconds=30)                     # for the last save to arrive


class Sample(BaseModel):
    piece_id: str
    started: str
    minutes: int = MINUTES                         # time allowed
    ended: str = ""                                # empty while the clock is running
    seconds: int | None = None                     # time used
    words: int | None = None
    words_per_minute: float | None = None
    late: bool = False                             # ended after the time was up; only words saved in time count
    version: int | None = None                     # the version of the piece that was measured; 0 if none was in time
    accuracy: float | None = None                  # filled in from the checker's Score
    range: dict[str, int] = {}

    @field_validator("started")
    @classmethod
    def _is_a_moment(cls, value: str) -> str:
        datetime.fromisoformat(value).timestamp()
        return value

    @property
    def deadline(self) -> datetime:
        return datetime.fromisoformat(self.started) + timedelta(minutes=self.minutes)


def start_sample(title: str = "", minutes: int = MINUTES) -> Piece:
    """An empty piece whose clock starts now. Save into it with `save`, then call `end_sample`."""
    started = store.now().isoformat(timespec="seconds")
    return store._create("sample", title, {}, {"sample": {"started": started, "minutes": max(1, int(minutes))}})


def get_sample(piece_id: str) -> Sample:
    found = _sample(piece_id, store.get_extras(piece_id))
    if found is None:
        raise NotFound
    return found


def _sample(piece_id: str, extras: dict[str, Any]) -> Sample | None:
    try:
        return Sample(**{**extras["sample"], "piece_id": piece_id})
    except (KeyError, TypeError, ValidationError):           # not a sample, or its record was damaged by hand
        return None


def _all() -> list[Sample]:
    found = (_sample(piece_id, extras) for piece_id, extras in store.list_extras("sample"))
    return [s for s in found if s is not None]


def end_sample(piece_id: str, text: str | None = None) -> Sample:
    """Stop the clock. `text` is the final text if it has not been saved yet. Calling it again changes nothing."""
    sample = get_sample(piece_id)
    if sample.ended:
        return sample
    moment = store.now()
    late = moment > sample.deadline + _GRACE
    piece = store.get(piece_id)
    version = _version_at_deadline(sample) if late else piece.version + 1      # the one written below
    counted = _text_of(piece_id, version) if late else (piece.text if text is None else text)
    if text is not None and text != piece.text:
        piece = piece.model_copy(update={"text": text})
    started = datetime.fromisoformat(sample.started)
    seconds = max(1, round((min(moment, sample.deadline) - started).total_seconds()))
    words = count_words(counted)
    sample = sample.model_copy(update={
        "ended": moment.isoformat(timespec="seconds"), "late": late, "version": version, "seconds": seconds, "words": words,
        "words_per_minute": round(words * 60 / seconds, 1)})
    store._save(piece.model_copy(update={"status": "finished"}), _set(sample))
    return sample


def measured_text(sample: Sample) -> str:
    """What was written in time. The piece itself may have been corrected since, with help."""
    return store.get(sample.piece_id).text if sample.version is None else _text_of(sample.piece_id, sample.version)


def score_sample(piece_id: str, accuracy: float, range: dict[str, int]) -> Sample:
    """Add what the checker found: accuracy and range as in contracts.Score."""
    sample = get_sample(piece_id).model_copy(update={"accuracy": accuracy, "range": range})
    store._save(store.get(piece_id), _set(sample))
    return sample


def samples() -> list[Sample]:
    """All finished samples, oldest first: the learner's own curve."""
    return sorted((s for s in _all() if s.ended), key=lambda s: s.started)


def running_sample() -> Sample | None:
    """The sample whose clock is still running, if any. No help should be given into it."""
    return next((s for s in _all() if not s.ended and store.now() <= s.deadline), None)


def _set(sample: Sample) -> Any:
    record = sample.model_dump(exclude={"piece_id"}, exclude_none=True)
    return lambda extras: extras.update(sample=record)


def _text_of(piece_id: str, version: int) -> str:
    return store.get(piece_id, version).text if version else ""


def _version_at_deadline(sample: Sample) -> int:
    last = (sample.deadline + _GRACE).timestamp()
    return next((v.version for v in store.history(sample.piece_id) if store._moment(v.saved) <= last), 0)

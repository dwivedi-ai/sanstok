"""What the learner has done, one line for each thing, in plain JSON that a person can read and mend.

`learning/journal-2026.jsonl` in the learner's folder. Lines are only ever added. Everything else, such as strengths,
cards and lessons done, is worked out from them, so there is nothing that can disagree with the journal. A line that
cannot be read is passed over and counted; a last line cut short by a crash is closed off before the next is written.
"""

from __future__ import annotations

import errno
import json
import logging
import os
import threading
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

from ..contracts import Bi
from ..paths import user_dir

log = logging.getLogger(__name__)
_lock = threading.RLock()


class NotWritten(Exception):
    """The disk is full or read-only. What was written down before is untouched."""
    code = "storage.failed"
    message = Bi(hi="यह लिखा नहीं जा सका, इसलिए गिना नहीं गया। हो सकता है डिस्क भरी हो या लिखने की अनुमति न हो। पहले का सब सुरक्षित है।",
                 en="This could not be written down, so it does not count yet. The disk may be full or read-only. Everything before it is safe.")


def folder() -> Path:
    return user_dir() / "learning"


def files() -> list[Path]:
    return sorted(folder().glob("journal-*.jsonl"))


def stamp() -> tuple[tuple[str, int, int], ...]:
    """Changes whenever a journal file changes, by us or by hand."""
    out = []
    for path in files():
        info = path.stat()
        out.append((str(path), info.st_size, info.st_mtime_ns))
    return tuple(out)


def add(do: str, now: datetime, **what: Any) -> dict[str, Any]:
    """Write one line and make sure it is on the disk, or raise NotWritten."""
    event = {"at": now.isoformat(timespec="seconds"), "do": do, **{k: v for k, v in what.items() if v not in (None, "", [], {})}}
    line = (json.dumps(event, ensure_ascii=False) + "\n").encode()
    with _lock:
        try:
            folder().mkdir(parents=True, exist_ok=True, mode=0o700)
            _append(folder() / f"journal-{now.year}.jsonl", line)
        except OSError as problem:
            log.error("the journal could not be written: %s", errno.errorcode.get(problem.errno or 0, "?"))
            raise NotWritten from None
    return event


def _append(path: Path, line: bytes) -> None:
    handle = os.open(path, os.O_RDWR | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        size = os.fstat(handle).st_size
        if size and os.pread(handle, 1, size - 1) != b"\n":
            line = b"\n" + line
        if os.write(handle, line) < len(line):     # the last free bytes of a full disk took a part of it
            os.ftruncate(handle, size)
            raise OSError(errno.ENOSPC, "")
        os.fsync(handle)
    finally:
        os.close(handle)


def read() -> Iterator[dict[str, Any] | None]:
    """Every event, oldest first; None for a line that cannot be read."""
    for path in files():
        with path.open("rb") as handle:
            for raw in handle:
                if raw.strip():
                    yield _event(raw)


def _event(raw: bytes) -> dict[str, Any] | None:
    try:
        event = json.loads(raw)
        datetime.fromisoformat(event["at"])
        return event if isinstance(event["do"], str) else None
    except (ValueError, KeyError, TypeError):
        return None

"""Writing files so that a crash or a full disk never leaves half a file."""

from __future__ import annotations

import contextlib
import os
import secrets
import shutil
from collections.abc import Iterator
from pathlib import Path

try:
    import fcntl
except ImportError:                                # Windows: one program at a time is assumed there
    fcntl = None                                   # type: ignore[assignment]

TEMPORARY = ".unfinished-"                         # anything with this prefix may be deleted


def temporary_name() -> str:
    return TEMPORARY + secrets.token_hex(6)


def sync_folder(folder: Path) -> None:
    """Make a rename survive a power cut. Not every system allows it."""
    with contextlib.suppress(OSError):
        fd = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def write_new(path: Path, data: bytes, mode: int = 0o600) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def replace_file(path: Path, data: bytes, mode: int = 0o600) -> None:
    """The file is always either the old one or the new one, complete."""
    temporary = path.with_name(temporary_name())
    try:
        write_new(temporary, data, mode)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(OSError):
            temporary.unlink(missing_ok=True)
        raise
    sync_folder(path.parent)


def write_folder(path: Path, files: dict[str, bytes], mode: int = 0o700, file_mode: int = 0o600) -> None:
    """Create a folder with all its files at once, or not at all."""
    temporary = path.with_name(temporary_name())
    try:
        temporary.mkdir(mode=mode)
        for name, data in files.items():
            write_new(temporary / name, data, file_mode)
        sync_folder(temporary)
        os.rename(temporary, path)
    except BaseException:
        shutil.rmtree(temporary, ignore_errors=True)
        raise
    sync_folder(path.parent)


@contextlib.contextmanager
def locked(folder: Path) -> Iterator[None]:
    """One writer or reader at a time, across threads and programs."""
    try:
        fd = os.open(folder / ".lock", os.O_RDWR | os.O_CREAT, 0o600)
    except OSError:                                # a read-only disk can still be read
        yield
        return
    try:
        if fcntl:
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)

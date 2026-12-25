"""The pieces a person writes, kept as plain files.

    pieces/2026-12-24-mama-balyam/
        text.txt                   the text, exactly as written
        about.yaml                 title, author, place, dates ...
        translation-hindi.txt      only if there is one; likewise translation-english.txt, explanation.txt
        history/0001/ 0002/ ...    a full copy of every version, the current one included

A version is first written to history as one complete folder, and only then copied to the files on top.
So at any moment the newest text exists whole in at least one place. If the program stops halfway, the
next reading finishes the copying. If someone edits the files in another program, the next reading
records that as a version of its own.
"""

from __future__ import annotations

import contextlib
import json
import os
import shutil
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from .. import paths
from ..contracts import Piece, PieceKind
from . import files, names
from .errors import Conflict, NotFound, StorageError, WritingError

TEXT = "text.txt"
ABOUT = "about.yaml"
LONG_PARTS = {
    "translation_hi": "translation-hindi.txt",
    "translation_en": "translation-english.txt",
    "explanation": "explanation.txt",
}
_FILES = [TEXT, *LONG_PARTS.values(), ABOUT]         # ABOUT last: when it is new, all the others are too
_ABOUT_FIELDS = ["title", "author", "place", "kind", "status", "audience", "purpose", "licence", "helped",
                 "vikrama_date", "created", "updated", "version", "glosses"]
_SET_BY_STORE = {"id", "created", "updated", "version"}
_HEADER = ("# इस रचना की जानकारी। आप इसे यहाँ भी बदल सकते हैं।\n"
           "# Facts about this piece. You may edit them here too.\n")

Contents = dict[str, bytes]
_Mark = tuple[tuple[str, int, int, int, int], ...]


class _Dumper(yaml.SafeDumper):
    """Quotes text with unusual line ends or control characters, which plain YAML would change."""


_Dumper.add_representer(str, lambda dumper, text: dumper.represent_scalar(
    "tag:yaml.org,2002:str", text, style=None if text.replace("\n", " ").isprintable() else '"'))


class Version(BaseModel):
    """One line of a piece's history. Open it with get(id, version)."""
    version: int
    saved: str
    title: str
    words: int
    outside: bool                                  # edited in another program


@dataclass(frozen=True)
class _State:
    """What is on disk now, as one consistent version."""
    number: int
    contents: Contents


# ------------------------------------------------------------------ places

def pieces_dir() -> Path:
    return paths.user_dir() / "pieces"


def trash_dir() -> Path:
    return paths.user_dir() / "trash"


def now() -> datetime:
    return datetime.now().astimezone()


@contextlib.contextmanager
def _session(create: bool = False) -> Iterator[Path]:
    root = pieces_dir()
    try:
        if create:
            root.mkdir(mode=0o700, parents=True, exist_ok=True)
        with files.locked(root):
            yield root
    except (OSError, shutil.Error):
        raise StorageError from None               # the original message would hold a file name


def _existing(root: Path, piece_id: str) -> Path:
    folder = names.folder_of(root, piece_id)
    if not folder.is_dir():
        raise NotFound
    return folder


# ------------------------------------------------------------------ files <-> Piece

def _read(folder: Path) -> Contents:
    found = {}
    for name in _FILES:
        with contextlib.suppress(FileNotFoundError):
            found[name] = (folder / name).read_bytes()
    return found


def _decode(data: bytes) -> str:
    """Other editors may add a byte order mark or save as UTF-16. Unreadable bytes show as U+FFFD; the
    bytes themselves stay in the history."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    return data.decode("utf-8-sig", errors="replace")


def _about(contents: Contents) -> dict[str, Any]:
    try:
        # BaseLoader makes every value a string, so "2026" typed as a title stays a title
        about = yaml.load(_decode(contents.get(ABOUT, b"")), Loader=yaml.BaseLoader)
    except yaml.YAMLError:
        return {}
    return about if isinstance(about, dict) else {}


def _extras(contents: Contents) -> dict[str, Any]:
    """Entries of about.yaml that are not part of Piece: a timed sample, a person's own notes."""
    return {k: v for k, v in _about(contents).items() if k not in Piece.model_fields}


def _piece(piece_id: str, state: _State, folder: Path) -> Piece:
    about = {k: v for k, v in _about(state.contents).items() if k in _ABOUT_FIELDS}
    outside = about.get("version") != str(state.number)
    changed = _modified(folder) if outside else ""
    fields: dict[str, Any] = {
        "title": piece_id, "kind": "journal", "created": changed, "updated": changed, **about,
        "text": _decode(state.contents.get(TEXT, b"")),
        **{field: _decode(state.contents.get(name, b"")) for field, name in LONG_PARTS.items()},
        "id": piece_id, "version": state.number,
    }
    if changed:
        fields["updated"] = changed
    while True:
        try:
            return Piece(**fields)
        except ValidationError as problem:         # a slip in a file edited by hand: use the default
            for error in problem.errors():
                name = str(error["loc"][0])
                if name in ("kind", "title", "created"):
                    fields[name] = {"kind": "journal", "title": piece_id, "created": changed or _modified(folder)}[name]
                else:
                    fields.pop(name, None)


def _modified(folder: Path) -> str:
    times = [f.stat().st_mtime for name in _FILES if (f := folder / name).exists()]
    return datetime.fromtimestamp(max(times, default=0)).astimezone().isoformat(timespec="seconds")


def _contents(piece: Piece, extras: dict[str, Any]) -> Contents:
    data = piece.model_dump()
    about = {k: data[k] for k in _ABOUT_FIELDS if data[k] not in ("", []) or k == "title"} | extras
    contents = {ABOUT: (_HEADER + yaml.dump(about, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=100)).encode(),
                TEXT: piece.text.encode()}
    contents.update({name: data[field].encode() for field, name in LONG_PARTS.items() if data[field]})
    return contents


def _check(piece: Piece) -> None:
    try:
        json.dumps(piece.model_dump(), ensure_ascii=False).encode()
    except UnicodeEncodeError:
        raise WritingError(
            "text.broken_character", "पाठ में एक टूटा हुआ अक्षर-चिह्न है, जिसे सहेजा नहीं जा सकता।",
            "The text contains half of a character pair, which cannot be stored.") from None


# ------------------------------------------------------------------ versions

def _numbers(folder: Path) -> list[int]:
    history = folder / "history"
    if not history.is_dir():
        return []
    return sorted(int(p.name) for p in history.iterdir() if p.name.isdecimal() and p.is_dir())


def _snapshot(folder: Path, number: int) -> Path:
    return folder / "history" / f"{number:04d}"


def _record(folder: Path, number: int, contents: Contents) -> None:
    (folder / "history").mkdir(mode=0o700, exist_ok=True)
    files.write_folder(_snapshot(folder, number), contents)


def _place(folder: Path, contents: Contents) -> None:
    for name in _FILES:
        if name not in contents:
            (folder / name).unlink(missing_ok=True)
        elif not (folder / name).exists() or (folder / name).read_bytes() != contents[name]:
            files.replace_file(folder / name, contents[name])


def _interrupted(on_disk: Contents, previous: Contents, newest: Contents) -> bool:
    """Did the program stop between recording a version and copying it to the files on top?"""
    return (on_disk.get(ABOUT) == previous.get(ABOUT) != newest.get(ABOUT)
            and all(on_disk.get(n) in (previous.get(n), newest.get(n)) for n in _FILES))


def _current(folder: Path) -> _State:
    """The newest version, after finishing an interrupted save or recording an edit made elsewhere."""
    on_disk, numbers = _read(folder), _numbers(folder)
    if not numbers:                                # a folder someone made by hand
        state = _State(number=1, contents=on_disk)
        with contextlib.suppress(OSError):
            _record(folder, 1, on_disk)
        return state
    number = numbers[-1]
    newest = _read(_snapshot(folder, number))
    if on_disk == newest:
        return _State(number=number, contents=newest)
    previous = _read(_snapshot(folder, numbers[-2])) if len(numbers) > 1 else {}
    lost = {n: newest[n] for n in (TEXT, ABOUT) if n in newest and n not in on_disk}
    if _interrupted(on_disk, previous, newest) or on_disk | lost == newest:
        with contextlib.suppress(OSError):         # still readable from history if the disk is full
            _place(folder, newest)
        return _State(number=number, contents=newest)
    edited = on_disk | lost
    if _about(newest) and not _about(edited):      # about.yaml no longer readable: keep the last good facts
        with contextlib.suppress(OSError):
            files.replace_file(folder / "about-unreadable.yaml", edited[ABOUT])
            files.replace_file(folder / ABOUT, newest[ABOUT])
        edited[ABOUT] = newest[ABOUT]
    if edited == newest:
        return _State(number=number, contents=newest)
    with contextlib.suppress(OSError):
        _record(folder, number + 1, edited)
        _place(folder, edited)
    return _State(number=number + 1, contents=edited)


def _write_version(folder: Path, number: int, contents: Contents) -> None:
    _record(folder, number, contents)              # from here on the text is safe
    with contextlib.suppress(OSError):             # if this fails, the next reading finishes it
        _place(folder, contents)
    for leftover in [*folder.glob(files.TEMPORARY + "*"), *(folder / "history").glob(files.TEMPORARY + "*")]:
        shutil.rmtree(leftover) if leftover.is_dir() else leftover.unlink(missing_ok=True)


def _keep_unmerged(folder: Path, text: str, current: Contents) -> bool:
    data = text.encode()
    if not data or data == current.get(TEXT):
        return False
    kept = sorted(folder.glob("not-merged-*.txt"))
    if not any(k.read_bytes() == data for k in kept):
        stamp = now().strftime("%Y-%m-%d-%H%M%S-%f")
        files.write_new(folder / f"not-merged-{stamp}.txt", data)
    return True


# ------------------------------------------------------------------ what the rest of the program uses

def create(kind: PieceKind = "journal", title: str = "", **fields: Any) -> Piece:
    """A new piece. `fields` may be any other field of Piece except id, dates and version."""
    return _create(kind, title, fields, {})


def _create(kind: PieceKind, title: str, fields: dict[str, Any], extras: dict[str, Any]) -> Piece:
    moment = now()
    stamp = moment.isoformat(timespec="seconds")
    try:
        if _SET_BY_STORE & fields.keys():
            raise ValueError
        piece = Piece(id="-", kind=kind, title=title, created=stamp, updated=stamp, **{"text": "", **fields})
    except ValueError:                             # its message would quote the writer's words
        raise WritingError("piece.bad_field", "रचना की जानकारी में कोई मान ठीक नहीं है।",
                           "One of the values given for the piece is not valid.") from None
    _check(piece)
    with _session(create=True) as root:
        taken = {p.name for p in root.iterdir()}
        if trash_dir().is_dir():
            taken |= {p.name for p in trash_dir().iterdir()}
        piece = piece.model_copy(update={"id": names.new_id(title, kind, moment.date(), taken)})
        contents = _contents(piece, extras)
        building = root / files.temporary_name()
        try:
            building.mkdir(mode=0o700)
            _record(building, 1, contents)
            _place(building, contents)
            os.rename(building, root / piece.id)
        except BaseException:
            shutil.rmtree(building, ignore_errors=True)
            raise
        files.sync_folder(root)
    return piece


def get(piece_id: str, version: int | None = None) -> Piece:
    """The piece as it is now, or as it was in an earlier version."""
    with _session() as root:
        folder = _existing(root, piece_id)
        state = _current(folder)
        if version is not None and version != state.number:
            if version not in _numbers(folder):
                raise NotFound
            folder = _snapshot(folder, version)
            state = _State(number=version, contents=_read(folder))
        return _piece(piece_id, state, folder)


def list_pieces(kind: PieceKind | None = None) -> list[Piece]:
    """Every piece, the most recently changed first."""
    if not pieces_dir().is_dir():
        return []
    with _session() as root:
        return [k.piece.model_copy() for k in _kept_in(root) if kind is None or k.piece.kind == kind]


def list_extras(kind: PieceKind) -> list[tuple[str, dict[str, Any]]]:
    """Of every piece of this kind the id, and what about.yaml holds besides the piece."""
    if not pieces_dir().is_dir():
        return []
    with _session() as root:
        return [(k.piece.id, dict(k.extras)) for k in _kept_in(root) if k.piece.kind == kind]


def list_trash() -> list[Piece]:
    """What was deleted, the most recently changed first. Nothing empties the trash folder by itself."""
    if not trash_dir().is_dir():
        return []
    with _session(create=True):
        return [k.piece.model_copy() for k in _kept_in(trash_dir())]


@dataclass(frozen=True)
class _Kept:
    mark: _Mark
    piece: Piece
    extras: dict[str, Any]


_kept: dict[Path, dict[str, _Kept]] = {}


def _kept_in(folder: Path) -> list[_Kept]:
    """Every piece in the folder, the most recently changed first. The list is asked for at every check of a text, so after
    years of writing it must not read all the files each time: only folders in which something has changed are read again."""
    before, now_there = _kept.get(folder, {}), {}
    with os.scandir(folder) as entries:
        names_there = [e.name for e in entries if e.is_dir(follow_symlinks=False) and not e.name.startswith(".")]
    for name in names_there:
        mark = _mark(folder / name)
        if not mark:                               # nothing of ours in it
            continue
        known = before.get(name)
        if known is None or known.mark != mark:
            state = _current(folder / name)
            known = _Kept(mark, _piece(name, state, folder / name), _extras(state.contents))
        now_there[name] = known
    _kept[folder] = now_there
    return sorted(now_there.values(), key=lambda k: _moment(k.piece.updated), reverse=True)


def _mark(folder: Path) -> _Mark:
    """Changes whenever one of the files does, also when another program puts back an older one. It is taken before
    reading: a change made in between is then seen the next time."""
    with os.scandir(folder) as entries:
        found = [(e.name, e.stat()) for e in entries if e.name in _FILES or e.name == "history"]
    return tuple(sorted((name, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns) for name, s in found))


def _moment(stamp: str) -> float:
    try:
        return datetime.fromisoformat(stamp).timestamp()
    except ValueError:                             # a date typed by hand
        return 0.0


def save(piece: Piece) -> Piece:
    """Store a new version and return it. `piece.version` must be the version the change was based on; if the
    piece has changed since, nothing is overwritten and Conflict is raised."""
    return _save(piece, None)


def _save(piece: Piece, change_extras: Callable[[dict[str, Any]], None] | None) -> Piece:
    _check(piece)
    with _session() as root:
        folder = _existing(root, piece.id)
        state = _current(folder)
        stored, extras = _piece(piece.id, state, folder), _extras(state.contents)
        before = dict(extras)
        if change_extras:
            change_extras(extras)
        kept = {name: getattr(stored, name) for name in _SET_BY_STORE}
        if "sample" in (stored.kind, piece.kind):  # a timed piece stays one, or its clock would be lost; no other becomes one
            kept["kind"] = stored.kind
        if piece.model_copy(update=kept) == stored and extras == before:
            return stored
        if piece.version != state.number:
            raise Conflict(_keep_unmerged(folder, piece.text, state.contents))
        new = piece.model_copy(update={**kept, "version": state.number + 1,
                                       "updated": now().isoformat(timespec="seconds")})
        _write_version(folder, new.version, _contents(new, extras))
        return new


def get_extras(piece_id: str) -> dict[str, Any]:
    with _session() as root:
        return _extras(_current(_existing(root, piece_id)).contents)


def finish(piece_id: str) -> Piece:
    piece = get(piece_id)
    if not piece.text.strip():
        raise WritingError("piece.empty", "अभी इसमें कुछ लिखा नहीं गया है।", "Nothing has been written in it yet.")
    return save(piece.model_copy(update={"status": "finished"}))


def history(piece_id: str) -> list[Version]:
    """All versions, newest first."""
    from .latin import count_words

    with _session() as root:
        folder = _existing(root, piece_id)
        _current(folder)
        found = []
        for number in reversed(_numbers(folder)):
            contents = _read(_snapshot(folder, number))
            piece = _piece(piece_id, _State(number=number, contents=contents), _snapshot(folder, number))
            found.append(Version(version=number, saved=piece.updated, title=piece.title,
                                 words=count_words(piece.text),
                                 outside=_about(contents).get("version") != str(number)))
        return found


def restore(piece_id: str, version: int) -> Piece:
    """Bring an earlier version back, as a new version. Nothing in between is lost."""
    old, current = get(piece_id, version), get(piece_id)
    return save(old.model_copy(update={"version": current.version}))


def delete(piece_id: str) -> None:
    """Move the piece, with its whole history, to the trash folder."""
    with _session() as root:
        folder = _existing(root, piece_id)
        _move(folder, trash_dir(), piece_id)


def undo_delete(piece_id: str) -> Piece:
    """Take the piece back out of the trash folder."""
    with _session() as root:
        folder = names.folder_of(trash_dir(), piece_id)
        if not folder.is_dir():
            raise NotFound
        if (root / piece_id).exists():
            raise WritingError("piece.exists", "इसी नाम की एक रचना पहले से है।", "A piece with this id already exists.")
        _move(folder, root, piece_id)
    return get(piece_id)


def _move(folder: Path, to: Path, name: str) -> None:
    to.mkdir(mode=0o700, parents=True, exist_ok=True)
    target, n = to / name, 1
    while target.exists():
        n += 1
        target = to / f"{name}-{n}"
    os.rename(folder, target)
    files.sync_folder(to)
    files.sync_folder(folder.parent)

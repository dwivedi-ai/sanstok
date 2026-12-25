"""Where a finished package may be put. The path comes from outside, so it is checked before anything is written."""

from __future__ import annotations

import os
from pathlib import Path

from ..paths import content_dir, data_dir, user_dir
from .errors import ApiError
from .settings import load

_REMOVABLE = ("/media", "/run/media", "/mnt", "/Volumes")     # USB sticks and other disks


def packages_dir() -> Path:
    return user_dir() / "packages"


def _refuse(hi: str, en: str) -> ApiError:
    return ApiError(422, "export.bad_folder", hi, en, ["folder"])


def export_folder(asked: str) -> Path:
    """The folder to put a package in: under the person's home, their sanstok folder or another disk; never a hidden
    folder, never among the pieces themselves or the program's own files."""
    asked = asked.strip() or load().export_folder.strip()
    if not asked:
        return packages_dir()
    if "\0" in asked or not (asked.startswith("~/") or os.path.isabs(asked)):
        raise _refuse("फ़ोल्डर का पूरा पता लिखिए, जैसे /home/नाम/Documents।", "Give the full address of the folder, such as /home/name/Documents.")
    try:
        folder = Path(asked).expanduser().resolve()
        exists, parent_exists = folder.is_dir(), folder.parent.is_dir()
        taken = folder.exists() and not exists
    except (OSError, RuntimeError, ValueError):
        raise _refuse("यह पता ठीक नहीं है।", "This address is not valid.") from None
    if taken or not (exists or parent_exists):
        raise _refuse("यह फ़ोल्डर नहीं मिला।", "This folder was not found.")
    if not _allowed(folder):
        raise _refuse("यहाँ रखना ठीक नहीं। अपने फ़ोल्डरों में से कोई चुनिए, जैसे Documents, या कोई पेन ड्राइव।",
                      "This is not a good place. Choose one of your own folders, such as Documents, or a USB stick.")
    return folder


def _allowed(folder: Path) -> bool:
    mine = user_dir().resolve()
    closed = [*(mine / name for name in ("pieces", "trash", "learning")), data_dir().resolve(), content_dir().resolve(), Path(__file__).resolve().parents[1]]
    if any(folder.is_relative_to(place) for place in closed):
        return False
    for root in (mine, Path.home().resolve(), *map(Path, _REMOVABLE)):
        if folder.is_relative_to(root):
            inside = folder.relative_to(root).parts
            return not any(part.startswith(".") for part in inside) and not (str(root) in _REMOVABLE and not inside)
    return False

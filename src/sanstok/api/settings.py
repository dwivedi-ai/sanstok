"""What the person has chosen: language, letters, text size. One small file in their own folder."""

from __future__ import annotations

import contextlib
import json
import logging
import os
import secrets
import threading
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import Field, ValidationError, create_model
from pydantic.fields import FieldInfo

from ..contracts import Lang, Model, Style
from ..paths import user_dir
from .errors import ApiError

log = logging.getLogger("sanstok.api")
_lock = threading.Lock()


class Settings(Model):
    language: Lang = "hi"
    latin: bool = False                            # Latin letters (IAST) beside the Devanagari
    text_size: int = Field(default=100, ge=50, le=300)          # percent
    hint_speed: Literal["slow", "normal", "quick"] = "normal"   # how soon hints lead to the answer
    theme: Literal["system", "light", "dark"] = "system"
    style: Style | None = None                     # how words are joined; None: the program goes by the lessons done
    author: str = Field(default="", max_length=300)             # put on new pieces
    place: str = Field(default="", max_length=300)
    export_folder: str = Field(default="", max_length=1000)     # empty: `packages` in the person's folder
    started: bool = False                          # the first-start page is done


def _optional(field: FieldInfo) -> Any:
    """The same type with the same limits, or nothing."""
    return (Annotated[field.annotation, *field.metadata] if field.metadata else field.annotation) | None


SettingsChange = create_model("SettingsChange", __base__=Model, __doc__="Only what changes.",
                              **{name: (_optional(field), None) for name, field in Settings.model_fields.items()})


def _path() -> Path:
    return user_dir() / "settings.json"


def _stored() -> dict[str, Any]:
    try:
        found = json.loads(_path().read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        log.warning("the settings could not be read; the usual ones are used")
        return {}
    return found if isinstance(found, dict) else {}


def load() -> Settings:
    """A value someone has spoilt by hand falls back to the usual one; the others stay."""
    found = {k: v for k, v in _stored().items() if k in Settings.model_fields}
    try:
        return Settings(**found)
    except ValidationError as problem:
        for error in problem.errors():
            found.pop(str(error["loc"][0]), None)
        return Settings(**found)


def change(new: dict[str, Any]) -> Settings:
    with _lock:
        settings = Settings.model_validate(load().model_dump() | new)
        path = _path()
        draft = path.with_name(f".settings-{secrets.token_hex(4)}")
        try:
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with os.fdopen(os.open(draft, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
                f.write(settings.model_dump_json(indent=1) + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(draft, path)
        except OSError:
            with contextlib.suppress(OSError):     # on a read-only disk even this is refused
                draft.unlink(missing_ok=True)
            raise ApiError(507, "storage.failed", "सेटिंग सहेजी नहीं जा सकी। हो सकता है डिस्क भरी हो।",
                           "The settings could not be saved. The disk may be full.") from None
        return settings

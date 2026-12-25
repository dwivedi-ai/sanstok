"""What the program says when something cannot be done: a code for the frontend and a sentence for the person.

No message ever repeats what the person wrote, and neither does the log: the text of a diary must not end up in either.
"""

from __future__ import annotations

import logging
import traceback
from pathlib import Path
from typing import Any

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from ..contracts import Bi, Model
from ..paths import MissingData

log = logging.getLogger("sanstok.api")
_HERE = Path(__file__).resolve().parents[1]
SETUP = "uv run sanstok setup"


class ErrorInfo(Model):
    code: str                                      # stable, for the program: "piece.not_found"
    message: Bi                                    # for the person
    fields: list[str] = []                         # for "request.invalid": which values were not right


class ErrorReply(Model):
    error: ErrorInfo


class ApiError(Exception):
    def __init__(self, status: int, code: str, hi: str, en: str, fields: list[str] | None = None):
        super().__init__(code)
        self.status, self.code, self.message, self.fields = status, code, Bi(hi=hi, en=en), fields or []


class PartUnavailable(ApiError):
    """A part of the program is not finished, or did not start. The others go on."""

    def __init__(self, name: str):
        super().__init__(503, "part.unavailable", f"प्रोग्राम का यह भाग अभी काम नहीं कर रहा: {name}। बाकी सब चलता रहेगा।",
                         f"This part of the program is not working at the moment: {name}. Everything else goes on.")
        self.part = name


def not_found(what: str, hi: str, en: str) -> ApiError:
    return ApiError(404, f"{what}.not_found", hi, en)


def invalid(code: str, hi: str, en: str, fields: list[str] | None = None) -> ApiError:
    return ApiError(422, code, hi, en, fields)


# Codes of errors that other modules raise with a bilingual `message` of their own.
_STATUS = {"piece.not_found": 404, "piece.bad_id": 400, "piece.changed_elsewhere": 409, "piece.exists": 409, "storage.failed": 507,
           "pdf.unavailable": 503}


def reply(status: int, code: str, message: Bi, fields: list[str] | None = None) -> JSONResponse:
    headers = {"Retry-After": "2"} if status == 503 else None
    return JSONResponse(ErrorReply(error=ErrorInfo(code=code, message=message, fields=fields or [])).model_dump(), status, headers)


def answer(problem: Exception) -> JSONResponse:
    """Any exception -> a clear reply in both languages."""
    if isinstance(problem, ApiError):
        return reply(problem.status, problem.code, problem.message, problem.fields)
    if isinstance(problem, MissingData):
        return reply(503, "data.missing", Bi(hi=f"भाषा का डेटा अभी नहीं है। टर्मिनल में यह चलाइए: {SETUP}",
                                             en=f"The language data is not here yet. Run this in a terminal: {SETUP}"))
    if isinstance(problem, RequestValidationError):
        return _invalid(problem)
    if isinstance(problem, HTTPException):
        return _http(problem)
    if isinstance(said := getattr(problem, "message", None), Bi):       # writing.WritingError, composer.CannotBuild
        code = getattr(problem, "code", "compose.cannot_build")
        return reply(_STATUS.get(code, 422), code, said)
    note(problem)
    return reply(500, "internal", Bi(hi="प्रोग्राम में कोई गड़बड़ी हुई। आपका सहेजा हुआ लेख सुरक्षित है।",
                                     en="Something went wrong inside the program. Your saved writing is safe."))


def note(problem: BaseException) -> None:
    """Log where it happened and what kind of error it was, but not its message, which may quote the person."""
    places = [f"{Path(f.filename).name}:{f.lineno}" for f in traceback.extract_tb(problem.__traceback__)
              if Path(f.filename).is_relative_to(_HERE)]
    log.error("%s at %s", type(problem).__name__, " < ".join(reversed(places[-6:])) or "?")


def _http(problem: HTTPException) -> JSONResponse:
    if problem.status_code == 404:
        return reply(404, "route.not_found", Bi(hi="यह पता इस प्रोग्राम में नहीं है।", en="There is nothing at this address."))
    if problem.status_code == 405:
        return reply(405, "route.method", Bi(hi="इस पते पर यह काम नहीं होता।", en="This address does not allow that action."))
    return reply(problem.status_code, "request.unreadable", Bi(hi="अनुरोध पढ़ा नहीं जा सका।", en="The request could not be read."))


def _invalid(problem: RequestValidationError) -> JSONResponse:
    if any(e["type"] == "json_invalid" for e in problem.errors()):
        return reply(400, "request.not_json", Bi(hi="अनुरोध सही JSON नहीं है।", en="The request is not valid JSON."))
    fields = list(dict.fromkeys(filter(None, map(_field, problem.errors()))))
    names = ", ".join(fields)
    return reply(422, "request.invalid", Bi(hi="अनुरोध में कोई मान ठीक नहीं है" + (f": {names}।" if names else "।"),
                                            en="A value in the request is not right" + (f": {names}." if names else ".")), fields)


def _field(error: dict[str, Any]) -> str:
    """Name of the field, but only where the name is ours: an unknown field or a key of a map comes from the person."""
    where = [str(p) for p in error["loc"][1:]]
    if error["type"] == "extra_forbidden":
        where = where[:-1]
    return ".".join(p for p in where if p.isdecimal() or p in known_fields())


_fields: set[str] = set()


def known_fields() -> set[str]:
    if not _fields:
        waiting = [Model]
        while waiting:
            model = waiting.pop()
            _fields.update(model.model_fields)
            waiting += model.__subclasses__()
    return _fields


def know(names: list[str]) -> None:
    """Names of path and query parameters."""
    known_fields().update(names)

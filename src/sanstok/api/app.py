"""Puts the server together."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator, Callable, Iterable
from contextlib import asynccontextmanager
from importlib import import_module
from importlib.metadata import version
from typing import Any

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from starlette.exceptions import HTTPException

from .errors import ErrorReply, PartUnavailable, answer, know, note
from .guard import Guard
from .parts import parts
from .site import Site

log = logging.getLogger("sanstok.api")
BASE = "/api/v1"
# Module of routes -> the addresses that answer "this part is not working" when it cannot be loaded.
ROUTES = {
    "general": ("home", "progress", "settings", "health", "sources"),
    "dictionary": ("dictionary",),
    "words": ("words",),
    "compose": ("text", "check", "read", "compose", "mistakes"),
    "learn": ("lessons", "exercises", "drills", "placement", "review"),
    "library": ("library",),
    "pieces": ("pieces", "trash", "samples", "packages", "licences", "templates"),
}
ABOUT = """Teaches Sanskrit writing from zero, checks what is written and preserves it. Runs on this computer only.

Everything a person reads is `{hi, en}`; Sanskrit is `{slp1, deva, iast}`: show `deva` or `iast`, never `slp1`.
Positions in a text count Unicode code points. Errors are `{"error": {"code", "message": {hi, en}}}`.
More, with a real example of every route: docs/API guide.md."""


def create_app(frontends: Iterable[str] = (), warm: bool = True) -> FastAPI:
    """`frontends`: addresses on this computer whose pages may talk to the server, such as http://localhost:5173."""
    @asynccontextmanager
    async def life(_: FastAPI) -> AsyncIterator[None]:
        parts.start(open_all=warm)
        yield
        await parts.stop()

    app = FastAPI(title="sanstok", version=version("sanstok"), description=ABOUT, lifespan=life, docs_url=None, redoc_url=None,
                  openapi_url=f"{BASE}/openapi.json", generate_unique_id_function=lambda route: route.name,
                  responses={"4XX": {"model": ErrorReply}, "5XX": {"model": ErrorReply}})
    app.add_middleware(Guard, frontends=tuple(frontends))
    for kind in (HTTPException, RequestValidationError):
        app.add_exception_handler(kind, _answer)
    for name, addresses in ROUTES.items():
        try:
            app.include_router(import_module(f"{__package__}.routes.{name}").api, prefix=BASE)
        except Exception as problem:
            note(problem)
            for address in addresses:
                app.add_api_route(f"{BASE}/{address}{{rest:path}}", _closed(name), methods=["GET", "POST", "PUT", "PATCH", "DELETE"], include_in_schema=False)
    app.router.default = Site(app.router.default)
    know([p.name for route in app.routes if isinstance(route, APIRoute) for p in (*route.dependant.path_params, *route.dependant.query_params)])
    return app


async def _answer(_: Any, problem: Exception) -> Any:
    return answer(problem)


def _closed(name: str) -> Callable[[], Any]:
    async def closed() -> Any:
        return answer(PartUnavailable(name))
    return closed

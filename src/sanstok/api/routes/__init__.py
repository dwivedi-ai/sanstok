"""The routes, one module for each part of the program. Each is loaded on its own, so that a broken part takes only its own routes along."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, Request, Response
from fastapi.routing import APIRoute

from ..errors import answer


class Route(APIRoute):
    """Turns every error of a route into a reply in both languages before anything else can log or show it."""

    def get_route_handler(self) -> Callable[[Request], Any]:
        original = super().get_route_handler()

        async def handler(request: Request) -> Response:
            try:
                return await original(request)
            except Exception as problem:
                return answer(problem)
        return handler


def router(tag: str) -> APIRouter:
    return APIRouter(route_class=Route, tags=[tag])

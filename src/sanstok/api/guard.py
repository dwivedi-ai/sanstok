"""Keeps other web pages out. The server listens on this computer only, but every page open in the browser can send
requests to this computer too, and what is kept here is private.

- Host must name this computer. A page that points its own name at 127.0.0.1 (DNS rebinding) sends its own name.
- Origin, when there is one, must be this server or the frontend named at start.
- Without Origin, a browser says in Sec-Fetch-Site that the request came from another site.
- A body must be declared as JSON, which a plain form of another page cannot do without asking first, and has a size limit.

An error that slips through everything else ends here, noted without its message.
"""

from __future__ import annotations

import re
from collections.abc import Awaitable, Callable, Iterable, MutableMapping
from typing import Any
from urllib.parse import urlsplit

from starlette.datastructures import Headers, MutableHeaders

from ..contracts import Bi
from .errors import answer, reply

Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]

LARGEST_BODY = 4 * 1024 * 1024
_HOST = re.compile(r"(127\.0\.0\.1|localhost|\[::1\])(?::\d{1,5})?", re.IGNORECASE)
_CHANGES = ("POST", "PUT", "PATCH", "DELETE")


def local_origin(address: str) -> str:
    """http://localhost:5173/ -> http://localhost:5173. Anything that is not on this computer is refused."""
    address = address.strip().rstrip("/").lower()
    try:
        parts = urlsplit(address)
        port = parts.port
    except ValueError:
        port, parts = None, urlsplit("")
    if parts.scheme not in ("http", "https") or not _HOST.fullmatch(parts.netloc) or port == 0 or address != f"{parts.scheme}://{parts.netloc}":
        raise ValueError("only an address on this computer, such as http://localhost:5173")
    return address


class Guard:
    def __init__(self, app: Any, frontends: Iterable[str] = (), largest_body: int = LARGEST_BODY):
        self.app, self.largest_body = app, largest_body
        self.frontends = frozenset(map(local_origin, frontends))

    async def __call__(self, scope: Message, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan":
            return await self.app(scope, receive, send)
        if scope["type"] != "http":
            return await send({"type": "websocket.close", "code": 1008})
        headers, started = Headers(scope=scope), False
        origin = headers.get("origin")
        trusted = origin is not None and origin in self._allowed(headers.get("host", ""))

        async def out(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                _mark(MutableHeaders(scope=message), origin if trusted else None)
            await send(message)

        refused = _refusal(scope["method"], headers, origin, trusted)
        if refused is None and scope["method"] == "OPTIONS":
            return await _preflight(out)
        if refused is None:
            body = await self._body(headers, receive)
            if body is None:
                refused = _refuse(413, "request.too_large", "यह बहुत बड़ा है। छोटे भागों में भेजिए।", "This is too large. Send it in smaller parts.")
            else:
                receive = _replayed(body, receive)
        if refused is not None:
            return await refused(scope, receive, out)
        try:
            await self.app(scope, receive, out)
        except Exception as problem:
            found = answer(problem)
            if not started:
                await found(scope, receive, out)

    def _allowed(self, host: str) -> set[str]:
        """The page may also be served by this very server, whatever its port."""
        own = {f"http://{host.lower()}"} if _HOST.fullmatch(host) else set()
        return own | self.frontends

    async def _body(self, headers: Headers, receive: Receive) -> bytes | None:
        """The whole body, or None when it is too large."""
        said = headers.get("content-length", "")
        if said.isdecimal() and int(said) > self.largest_body:
            return None
        found = bytearray()
        while True:
            message = await receive()
            if message["type"] != "http.request":
                return bytes(found)
            found += message.get("body", b"")
            if len(found) > self.largest_body:
                return None
            if not message.get("more_body"):
                return bytes(found)


def _refusal(method: str, headers: Headers, origin: str | None, trusted: bool) -> Any | None:
    if len(headers.getlist("host")) != 1 or not _HOST.fullmatch(headers["host"]):
        return _refuse(403, "host.not_local", "यह प्रोग्राम केवल इसी कंप्यूटर से खुलता है।", "This program can only be opened from this computer.")
    if not trusted and (origin is not None or headers.get("sec-fetch-site", "none") not in ("none", "same-origin")):
        return _refuse(403, "origin.not_allowed", "किसी दूसरे वेब पन्ने को यहाँ से पढ़ने की अनुमति नहीं है।", "Other web pages are not allowed to read from here.")
    if method in _CHANGES:
        has_body = headers.get("content-length", "0") != "0" or "transfer-encoding" in headers
        if has_body and headers.get("content-type", "").partition(";")[0].strip().lower() != "application/json":
            return _refuse(415, "request.not_json", "अनुरोध JSON में होना चाहिए।", "The request must be JSON.")
    return None


async def _preflight(send: Send) -> None:
    await send({"type": "http.response.start", "status": 204, "headers": [
        (b"access-control-allow-methods", b"GET, POST, PUT, PATCH, DELETE"), (b"access-control-allow-headers", b"content-type"),
        (b"access-control-max-age", b"600")]})
    await send({"type": "http.response.body", "body": b""})


def _mark(headers: MutableHeaders, origin: str | None) -> None:
    headers.setdefault("cache-control", "no-store")
    headers["x-content-type-options"] = "nosniff"
    headers["cross-origin-resource-policy"] = "same-origin"
    headers["vary"] = "Origin"
    if origin:
        headers["access-control-allow-origin"] = origin


def _refuse(status: int, code: str, hi: str, en: str) -> Any:
    return reply(status, code, Bi(hi=hi, en=en))


def _replayed(body: bytes, receive: Receive) -> Receive:
    given = False

    async def again() -> Message:
        nonlocal given
        if given:
            return await receive()
        given = True
        return {"type": "http.request", "body": body, "more_body": False}
    return again

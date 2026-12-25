"""The pages of the program: the built frontend (`npm run build` in frontend/), handed out by this same server.

The frontend finds its own way among its pages, so every address outside /api that is not a file gets index.html.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from starlette.responses import FileResponse, HTMLResponse, Response

FOLDER = Path(__file__).parent.parent / "site"
# Everything comes from this server. The editor writes its styles into the page, and the preview of a finished piece carries
# its font within itself, hence the two exceptions.
POLICY = ("default-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; "
          "form-action 'self'; frame-ancestors 'none'")
_NOT_BUILT = """<!doctype html><html lang="hi"><meta charset="utf-8"><title>sanstok</title>
<body style="font:18px/1.7 system-ui;max-width:36em;margin:4em auto;padding:0 1em">
<p>प्रोग्राम चल रहा है, पर उसके पन्ने अभी नहीं बने। यह आदेश चलाइए और पेज फिर खोलिए:</p>
<p lang="en">The program is running, but its pages are not built yet. Run this command and open the page again:</p>
<pre>uv run sanstok setup --only pages</pre></body></html>"""


class Site:
    """Answers what no route of the API has answered. `other` is asked for addresses under /api and for changes."""

    def __init__(self, other: Callable[..., Awaitable[None]], folder: Path = FOLDER):
        self.other, self.folder = other, folder

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        path = scope["path"]
        if scope["type"] != "http" or scope["method"] not in ("GET", "HEAD") or path == "/api" or path.startswith("/api/"):
            return await self.other(scope, receive, send)
        await self._answer(path)(scope, receive, send)

    def _answer(self, path: str) -> Response:
        start = self.folder / "index.html"
        if not start.is_file():
            return HTMLResponse(_NOT_BUILT, status_code=503, headers={"content-security-policy": POLICY})
        found = self._file(path.lstrip("/"))
        if found is not None:
            # The names of these files change with their contents.
            lasting = path.startswith("/assets/")
            return FileResponse(found, headers={"cache-control": "max-age=31536000, immutable" if lasting else "no-cache"})
        if path.startswith("/assets/"):
            return Response(status_code=404)
        return FileResponse(start, headers={"cache-control": "no-cache", "content-security-policy": POLICY, "referrer-policy": "no-referrer"})

    def _file(self, name: str) -> Path | None:
        if not name or "\0" in name:
            return None
        found = (self.folder / name).resolve()
        return found if found.is_relative_to(self.folder.resolve()) and found.is_file() else None

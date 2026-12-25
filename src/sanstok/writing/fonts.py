"""The two open fonts used in lasting copies. Both carry the SIL Open Font License 1.1.

Shobhika draws every Sanskrit cluster we tested; Tiro supplies the few Latin letters it lacks.
"""

from __future__ import annotations

import hashlib
import io
import json
import urllib.request
import zipfile
from collections.abc import Callable
from pathlib import Path

from .. import paths
from ..contracts import Bi
from . import files

MAIN = "Shobhika-Regular.otf"
SPARE = "TiroDevanagariSanskrit-Regular.ttf"

_SHOBHIKA = "https://github.com/Sandhi-IITBombay/Shobhika/releases/download/v1.05/Shobhika-1.05.zip"
_TIRO = ("https://raw.githubusercontent.com/google/fonts/0a4e664278672b333fb7404ef9cc1782365bc037/ofl/tirodevanagarisanskrit/")
_FILES = {                                         # name: (address, sha256)
    MAIN: (_SHOBHIKA, "bde48974337ea665b930d956c26d0b3884f1bc0549769bfb7d82caa3e0af181f"),
    "Shobhika-OFL.txt": (
        "https://raw.githubusercontent.com/Sandhi-IITBombay/Shobhika/5fb0c9d1c4f5cb7cf36ff68ce5c590cd0556ed39/OFL.txt",
        "eee1effb3cf37dd5457107fa372d969b16c6f60f340cc9ae5af6570f8392d783"),
    SPARE: (_TIRO + SPARE, "75ae873e5e3f9c30fb962a3d283b9f5e7bc5bca57822a2aa926753b297b150ca"),
    "TiroDevanagariSanskrit-OFL.txt": (_TIRO + "OFL.txt", "2ed6051706542c5d6d96480318152b17900bb6d4dbadb11d7d5d6464d8b3e0dd"),
}


def folder() -> Path:
    return paths.data_dir() / "fonts"


def problem() -> Bi | None:
    """Why the fonts cannot be used, or None."""
    if all((folder() / name).is_file() for name in (MAIN, SPARE)):
        return None
    return Bi(hi="फ़ॉन्ट नहीं मिले। यह चलाइए: uv run sanstok setup",
              en="The fonts are missing. Run: uv run sanstok setup")


def build(progress: Callable[[str], None] = lambda message: None) -> None:
    """Download the fonts, unless they are already here. Each file must match its known checksum."""
    folder().mkdir(parents=True, exist_ok=True)
    for name, (address, wanted) in _FILES.items():
        target = folder() / name
        if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == wanted:
            continue
        progress(f"font: {name}")
        with urllib.request.urlopen(address, timeout=60) as answer:
            data = answer.read()
        if address.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                data = archive.read(next(n for n in archive.namelist() if n.endswith("/" + name)))
        if hashlib.sha256(data).hexdigest() != wanted:
            raise ValueError(f"{name}: the download is not the expected file")
        files.replace_file(target, data, 0o644)
    record = {name: {"url": address, "sha256": digest} for name, (address, digest) in _FILES.items()}
    files.replace_file(folder() / "BUILD.json", (json.dumps(record, indent=1) + "\n").encode(), 0o644)

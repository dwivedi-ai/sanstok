"""Fetches the Digital Corpus of Sanskrit and keeps it as one zip file with a BUILD.json beside it."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from collections.abc import Callable
from datetime import date
from pathlib import Path

from ..paths import MissingData, data_dir

URL = "https://github.com/OliverHellwig/sanskrit"
COMMIT = "8aeed5a1343d0e48b64eb32af8c00e8c6eb29359"          # 24 August 2026
_FOLDER = "dcs/data/conllu"
_WANTED = ("files", "readme.md", "lookup/dictionary.csv", "lookup/chapter-info.xml")
_MACHINE_PARSED = "*.conllu_parsed"                           # the same chapters again, with automatic syntax trees

Progress = Callable[[str, float], None]


def folder() -> Path:
    return data_dir() / "sources" / "dcs"


def archive() -> Path:
    path = folder() / "conllu.zip"
    if not path.exists():
        raise MissingData(f"{path} is missing. Run: uv run sanstok setup")
    return path


def fetch(progress: Progress = lambda say, share: None) -> Path:
    """Downloads the pinned commit (about 150 MB on the wire) unless it is already here."""
    target = folder() / "conllu.zip"
    if target.exists():
        return target
    folder().mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=".fetch-", dir=folder()))
    try:
        progress("Downloading the Digital Corpus of Sanskrit", 0.0)
        committed = _checkout(work)
        progress("Packing", 0.8)
        packed = folder() / "conllu.zip.part"
        counts = _pack(work / _FOLDER, packed)
        packed.replace(target)
        _write_build(target, committed, counts)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return target


def chapters(source: zipfile.ZipFile) -> list[str]:
    """Archive names of all chapters. DCS has one empty file (Revakhanda 230), which is left out."""
    return [entry.filename for entry in source.infolist() if entry.filename.startswith("files/") and entry.file_size]


def _checkout(work: Path) -> str:
    def git(*args: str) -> str:
        done = subprocess.run(["git", "-C", str(work), *args], check=True, capture_output=True, text=True)
        return done.stdout.strip()

    git("init", "-q")
    git("remote", "add", "origin", URL + ".git")
    git("config", "core.quotepath", "off")
    git("sparse-checkout", "set", "--no-cone", *(f"/{_FOLDER}/{name}" for name in _WANTED), "!" + _MACHINE_PARSED)
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", COMMIT)
    git("-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD")
    return git("log", "-1", "--format=%cI")


def _pack(root: Path, target: Path) -> dict[str, int | str]:
    """Same input, same archive: names sorted, no dates. The digest is over contents, not over the zip."""
    digest, files, size = hashlib.sha256(), 0, 0
    names = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        for name in names:
            data = (root / name).read_bytes()
            digest.update(f"{hashlib.sha256(data).hexdigest()}  {name}\n".encode())
            out.writestr(zipfile.ZipInfo(name), data, zipfile.ZIP_DEFLATED)
            files += name.startswith("files/")
            size += len(data)
    return {"chapters": files, "files": len(names), "bytes_unpacked": size, "contents_sha256": digest.hexdigest()}


def _write_build(target: Path, committed: str, counts: dict[str, int | str]) -> None:
    with target.open("rb") as stream:
        zip_digest = hashlib.file_digest(stream, "sha256").hexdigest()
    build = {
        "name": "Digital Corpus of Sanskrit (DCS), CoNLL-U files",
        "author": "Oliver Hellwig",
        "url": f"{URL}/tree/{COMMIT}/{_FOLDER}",
        "commit": COMMIT,
        "committed": committed,
        "fetched": date.today().isoformat(),
        "licence": "CC BY 4.0",
        "licence_stated_in": "readme.md in the archive, section License",
        "taken": list(_WANTED),
        "left_out": _MACHINE_PARSED,
        **counts,
        "conllu.zip_sha256": zip_digest,
    }
    (folder() / "BUILD.json").write_text(json.dumps(build, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

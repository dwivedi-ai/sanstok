"""From an empty data folder to a working program: `sanstok setup`.

The data is made of items. Each names the files that show it is there, the items it is made from, and who makes it: the
module that uses it, never this one. Downloads come first, so that the rest can go on without a network.

It can be stopped at any time and run again: what is finished is kept, a half-made file never stands under its final name,
and an item is made again when something it was made from has changed. `SETUP.json` in the data folder remembers that.
"""

from __future__ import annotations

import contextlib
import gc
import hashlib
import http.client
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Literal

from . import paths
from .contracts import Bi, Model

try:
    import fcntl
except ImportError:                                # Windows
    fcntl = None                                   # type: ignore[assignment]

Say = Callable[[str, float | None], None]          # what is being done, and how far along it is (0 to 1) if known
MB = 1024 * 1024
RECORD = "SETUP.json"

VIDYUT = "https://github.com/ambuda-org/vidyut/releases/download/py-0.4.0/data-0.4.0.zip"
VIDYUT_SHA256 = "5269cda86451a75dbc93b605f6864bb5a52cc79d66da02f18f30cf87d0059ecb"


class SetupError(Exception):
    """Something the person can do something about, in both languages."""

    def __init__(self, hi: str, en: str):
        super().__init__(en)
        self.message = Bi(hi=hi, en=en)


class Offline(SetupError):
    pass


def _offline() -> Offline:
    return Offline("इंटरनेट से डेटा नहीं आ सका। जो बन चुका है, वह सुरक्षित है। नेटवर्क ठीक होने पर यही आदेश फिर चलाइए।",
                   "The data could not be downloaded. What is finished is kept. Run the same command again when the network works.")


# ------------------------------------------------------------------ the items

@dataclass(frozen=True)
class Item:
    key: str
    title: Bi
    makes: tuple[str, ...]                         # files in the data folder that show it is there
    make: Callable[[Say], None]
    needs: tuple[str, ...] = ()                    # keys of the items it is made from
    keeps: int = 0                                 # MB it takes for good, and MB more while it is being made
    extra: int = 0
    online: bool = False
    place: Callable[[], Path] = paths.data_dir     # where `makes` stand
    by_name_only: bool = False                     # part of the program: made only when gone or asked for
    form: Callable[[], Any] = lambda: 1            # grows when the program expects another shape of the file


class ItemState(Model):
    key: str
    title: Bi
    state: Literal["there", "missing"]


def _vidyut(say: Say) -> None:
    folder = paths.data_dir() / "vidyut"
    folder.parent.mkdir(parents=True, exist_ok=True)
    packed, draft = folder.with_name("vidyut.zip.part"), folder.with_name("vidyut.part")
    try:
        _download(VIDYUT, packed, VIDYUT_SHA256, say)
        shutil.rmtree(draft, ignore_errors=True)
        draft.mkdir()
        with zipfile.ZipFile(packed) as archive:
            _unpack(archive, draft)
        files = {p.relative_to(draft).as_posix(): p for p in sorted(draft.rglob("*")) if p.is_file()}
        record = {"name": "Vidyut linguistic data 0.4.0", "url": VIDYUT, "licence": "MIT", "credit": "Ambuda project",
                  "date": date.today().isoformat(), "zip_sha256": VIDYUT_SHA256,
                  "files": {name: {"bytes": p.stat().st_size, "sha256": _sha256(p)} for name, p in files.items()}}
        (draft / "BUILD.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
        if folder.exists():
            shutil.rmtree(folder)
        draft.rename(folder)
    finally:
        packed.unlink(missing_ok=True)
        shutil.rmtree(draft, ignore_errors=True)


def _unpack(archive: zipfile.ZipFile, folder: Path) -> None:
    for entry in archive.infolist():
        target = (folder / entry.filename).resolve()
        if not target.is_relative_to(folder.resolve()):
            raise SetupError("डाउनलोड की गई फ़ाइल ठीक नहीं है।", "The downloaded file is not as expected.")
        archive.extract(entry, folder)


def _download(url: str, target: Path, wanted: str, say: Say) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "dictionary-setup/1.0"})
    digest, done = hashlib.sha256(), 0
    with urllib.request.urlopen(request, timeout=60) as source, target.open("wb") as out:
        total = int(source.headers.get("Content-Length") or 0)
        while chunk := source.read(MB):
            out.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            say("downloading", done / total if total else None)
    if digest.hexdigest() != wanted:
        raise SetupError("डाउनलोड अधूरा या बदला हुआ है। फिर से चलाइए।", "The download is incomplete or has changed. Run it again.")


def _fonts(say: Say) -> None:
    from .writing import fonts
    fonts.build(lambda text: say(text, None))


def _word_lists(say: Say) -> None:
    from .dictionary.fetching import fetch
    fetch(lambda text: say(text, None))


def _corpus_text(say: Say) -> None:
    from .corpus import source
    if shutil.which("git") is None:
        raise SetupError("इसके लिए git चाहिए। उसे स्थापित करके फिर चलाइए।", "This needs git. Install it and run setup again.")
    for left in source.folder().glob(".fetch-*"):  # of a run that was killed: up to a gigabyte
        shutil.rmtree(left, ignore_errors=True)
    try:
        source.fetch(say)
    except subprocess.CalledProcessError:
        raise _offline() from None


def _forms_folder() -> Path:
    return Path(__file__).with_name("forms")


def _roots(say: Say) -> None:
    """Both lists come with the program and stand among its own files, so a failure puts the old ones back."""
    sources = paths.data_dir() / "sources"
    lists = [_forms_folder() / name for name in ("roots.tsv", "nouns.txt")]
    before = {path: path.read_bytes() for path in lists if path.is_file()}
    try:
        for n, (text, module, source) in enumerate((("verb roots", "build_roots", sources / "ashtadhyayi" / "data.txt"),
                                                    ("nouns made from roots, about two minutes", "build_nouns", sources / "dcs-lookup" / "dictionary.csv"))):
            say(text, n / 2)
            subprocess.run([sys.executable, "-m", f"sanstok.forms.{module}", str(source)], check=True, capture_output=True)
    except BaseException:
        for path, data in before.items():
            path.write_bytes(data)
        raise


def _corpus(say: Say) -> None:
    from . import corpus
    corpus.build(say)


def _dictionary(say: Say) -> None:
    from .dictionary.building import build
    build(lambda text: say(text, None))


def _reader(say: Say) -> None:
    from . import reader
    reader.build(say)


def _frontend() -> Path:
    return Path(__file__).parents[2] / "frontend"


def _site() -> Path:
    from .api.site import FOLDER
    return FOLDER


def _pages(say: Say) -> None:
    """The screens: `npm ci` and `npm run build` in frontend/, written into the program's own folder."""
    folder, npm = _frontend(), shutil.which("npm")
    if not folder.is_dir():
        raise SetupError("पन्नों का स्रोत (frontend) यहाँ नहीं है।", "The source of the pages (frontend) is not here.")
    if npm is None:
        raise SetupError("इसके लिए Node.js (22 या नया) चाहिए। उसे स्थापित करके फिर चलाइए।", "This needs Node.js (22 or newer). Install it and run setup again.")
    installed, wanted = folder / "node_modules" / ".package-lock.json", folder / "package-lock.json"
    if not installed.is_file() or installed.stat().st_mtime < wanted.stat().st_mtime:
        say("downloading the tools that build the pages", None)
        if subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=folder, capture_output=True).returncode:
            raise SetupError("पन्ने बनाने के साधन नहीं आ सके। नेटवर्क जाँचिए, या frontend फ़ोल्डर में npm ci चलाकर कारण देखिए।",
                             "The tools that build the pages did not arrive. Check the network, or run npm ci in the folder frontend to see why.")
    say("building", 0.5)
    built = subprocess.run([npm, "run", "build"], cwd=folder, capture_output=True, text=True)
    if built.returncode:
        raise SetupError("पन्ने नहीं बन सके। frontend फ़ोल्डर में npm run build चलाकर कारण देखिए।",
                         "The pages could not be built. Run npm run build in the folder frontend to see why.")


def _pages_source() -> list[int]:
    """Changes whenever a file of the frontend does."""
    folder = _frontend()
    files = [path for name in ("src", "public") for path in (folder / name).rglob("*") if path.is_file()]
    files += [path for name in ("index.html", "package-lock.json", "vite.config.ts") if (path := folder / name).is_file()]
    return [len(files), max((path.stat().st_mtime_ns for path in files), default=0)]


def _constant(module: str, name: str) -> Callable[[], Any]:
    def read() -> Any:
        from importlib import import_module
        return getattr(import_module(f"sanstok.{module}"), name, 1)
    return read


_SOURCES = tuple(f"sources/{name}/BUILD.json" for name in ("dcs-lookup", "vaidya", "ashtadhyayi", "wiktionary"))

ITEMS: tuple[Item, ...] = (
    # First, and always tried: once its tools are here it needs no network.
    Item("pages", Bi(hi="प्रोग्राम के पन्ने", en="The pages of the program"), ("index.html",), _pages, keeps=5, extra=250, online=True,
         place=_site, form=_pages_source),
    Item("vidyut", Bi(hi="व्याकरण का इंजन (Vidyut)", en="Grammar engine data (Vidyut)"),
         ("vidyut/prakriya/dhatupatha.tsv", "vidyut/kosha/padas.fst", "vidyut/kosha/registry.msgpack"), _vidyut, keeps=80, extra=120, online=True),
    Item("fonts", Bi(hi="छपाई के फ़ॉन्ट", en="Fonts for printing"),
         ("fonts/Shobhika-Regular.otf", "fonts/TiroDevanagariSanskrit-Regular.ttf"), _fonts, keeps=2, extra=10, online=True),
    Item("word_lists", Bi(hi="शब्दकोशों के स्रोत (3 GB पढ़ता है, 90 MB रखता है)", en="Sources of the dictionary (reads 3 GB, keeps 90 MB)"),
         _SOURCES, _word_lists, keeps=100, extra=50, online=True),
    Item("roots", Bi(hi="धातुओं की सूची (प्रोग्राम के साथ आती है)", en="List of verb roots (comes with the program)"),
         ("roots.tsv", "nouns.txt"), _roots, ("vidyut", "word_lists"), place=_forms_folder, by_name_only=True),
    Item("corpus_text", Bi(hi="पुराने ग्रंथ (Digital Corpus of Sanskrit)", en="Old texts (Digital Corpus of Sanskrit)"),
         ("sources/dcs/conllu.zip",), _corpus_text, keeps=150, extra=1300, online=True),
    Item("corpus", Bi(hi="ग्रंथों की सूची", en="Index of the old texts"), ("corpus.db",), _corpus, ("corpus_text",), keeps=280, extra=300,
         form=_constant("corpus.make", "SCHEMA_VERSION")),
    Item("dictionary", Bi(hi="शब्दकोश", en="Dictionary"), ("dictionary.db",), _dictionary, ("vidyut", "word_lists", "roots", "corpus"), keeps=180, extra=200,
         form=_constant("dictionary.building", "FORMAT")),
    Item("reader", Bi(hi="पाठ पढ़ने की तालिका", en="Table for reading texts"), ("reader.msgpack",), _reader, ("corpus",), keeps=12, extra=12,
         form=_constant("reader.make", "FORMAT")),
)
KEYS = tuple(item.key for item in ITEMS)
_BY_KEY = {item.key: item for item in ITEMS}


# ------------------------------------------------------------------ what is there

def _files(item: Item) -> list[Path]:
    return [item.place() / name for name in item.makes]


def is_there(item: Item) -> bool:
    return all(path.is_file() for path in _files(item))


def states() -> list[ItemState]:
    """Quick enough to ask at any time: only looks whether the files exist."""
    return [ItemState(key=i.key, title=i.title, state="there" if is_there(i) else "missing") for i in ITEMS]


def _record() -> dict[str, Any]:
    try:
        found = json.loads((paths.data_dir() / RECORD).read_text(encoding="utf-8"))
        return found if isinstance(found, dict) else {}
    except (OSError, ValueError):
        return {}


def _stamp(item: Item) -> list[list[int]]:
    return [[(s := path.stat()).st_size, s.st_mtime_ns] for path in _files(item)]


def _made_from(item: Item) -> dict[str, Any]:
    return {"form": item.form(), "from": {key: _stamp(_BY_KEY[key]) for key in item.needs}}


def is_fresh(item: Item) -> bool:
    """There, and made from what is there now. Data that was put here in another way is taken as it is."""
    if not is_there(item):
        return False
    said = _record().get(item.key)
    return item.by_name_only or said is None or said == _made_from(item)


def damaged(item: Item) -> list[str]:
    """Downloaded files that differ from the checksums noted when they came. For `sanstok doctor`."""
    found = []
    for folder in sorted({path.parent for path in _files(item)} | ({paths.data_dir() / "vidyut"} if item.key == "vidyut" else set())):
        for name, wanted in _checksums(folder / "BUILD.json"):
            path = folder / name
            if not path.is_file() or _sha256(path) != wanted:
                found.append(f"{folder.name}/{name}")
    return found


def _checksums(build: Path) -> Iterator[tuple[str, str]]:
    """The builders write their BUILD.json in three ways."""
    try:
        said = json.loads(build.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    for key, value in said.items():
        if key.endswith("_sha256") and (name := key.removesuffix("_sha256")) == "conllu.zip":
            yield name, value
    for name, about in (said.get("files") if isinstance(said.get("files"), dict) else said).items():
        if isinstance(about, dict) and "sha256" in about:
            yield name, about["sha256"]


def _sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


# ------------------------------------------------------------------ making it

@dataclass
class Report:
    made: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    failed: dict[str, Bi] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.failed


def plan(again: Iterable[str] = (), only: Iterable[str] | None = None) -> list[Item]:
    """What has to be made, in order: what is missing or out of date, and what was asked for. `only` leaves the rest alone."""
    asked, wanted, out = set(again), set(KEYS if only is None else only), []
    for item in ITEMS:
        anew = any(key in {i.key for i in out} for key in item.needs) and not item.by_name_only
        if item.key in asked or item.key in wanted and (anew or not is_fresh(item)):
            out.append(item)
    return out


def space_needed(items: list[Item]) -> int:
    """MB: all that stays, and room for the most demanding step."""
    return sum(i.keeps for i in items) + max((i.extra for i in items), default=0)


def run(progress: Callable[[Item, str, float | None], None], again: Iterable[str] = (), only: Iterable[str] | None = None) -> Report:
    folder = paths.data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    with _alone(folder):
        todo = plan(again, only)
        report = Report(kept=[i.key for i in ITEMS if i not in todo])
        _check_space(folder, todo)
        offline = False
        for item in todo:
            if missing := [_BY_KEY[key].title for key in item.needs if key in report.failed or not is_there(_BY_KEY[key])]:
                report.failed[item.key] = Bi(hi=f"पहले यह चाहिए: {', '.join(t.hi for t in missing)}", en=f"this is needed first: {', '.join(t.en for t in missing)}")
            elif item.online and offline:
                report.failed[item.key] = _offline().message
            else:
                try:
                    _make(item, progress)
                    report.made.append(item.key)
                except SetupError as problem:
                    offline |= isinstance(problem, Offline)
                    report.failed[item.key] = problem.message
        return report


def _make(item: Item, progress: Callable[[Item, str, float | None], None]) -> None:
    progress(item, "", 0.0)
    made_from = _made_from(item)
    try:
        item.make(lambda text, share=None: progress(item, text, share))
    except SetupError:
        raise
    except urllib.error.HTTPError as problem:
        raise SetupError(f"स्रोत ने फ़ाइल नहीं दी (HTTP {problem.code})। थोड़ी देर बाद फिर चलाइए।",
                         f"The source did not give the file (HTTP {problem.code}). Try again later.") from None
    except (urllib.error.URLError, TimeoutError, ConnectionError, EOFError, http.client.HTTPException):
        raise _offline() from None
    except OSError as problem:
        raise SetupError(f"फ़ाइल लिखी या पढ़ी नहीं जा सकी: {problem.strerror}", f"A file could not be written or read: {problem.strerror}") from None
    except Exception as problem:                   # a fault of the builder: name it, and go on with the rest
        raise SetupError(f"यह नहीं बन सका ({type(problem).__name__}: {problem})", f"This could not be made ({type(problem).__name__}: {problem})") from None
    finally:
        gc.collect()
    if not is_there(item):
        raise SetupError("काम पूरा हुआ, पर फ़ाइल नहीं बनी।", "The work ended, but the file is not there.")
    draft = paths.data_dir() / f"{RECORD}.part"
    draft.write_text(json.dumps(_record() | {item.key: made_from}, indent=1) + "\n", encoding="utf-8")
    os.replace(draft, paths.data_dir() / RECORD)
    progress(item, "", 1.0)


def _check_space(folder: Path, todo: list[Item]) -> None:
    free, needed = shutil.disk_usage(folder).free // MB, space_needed(todo)
    if free < needed:
        raise SetupError(f"डिस्क में जगह कम है: {needed} MB चाहिए, {free} MB खाली है।", f"Not enough room on the disk: {needed} MB needed, {free} MB free.")


@contextlib.contextmanager
def _alone(folder: Path) -> Iterator[None]:
    """Two setups at a time would write into each other's files."""
    with (folder / ".setup-lock").open("w") as lock:
        if fcntl:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise SetupError("एक सेटअप पहले से चल रहा है।", "Another setup is already running.") from None
        yield

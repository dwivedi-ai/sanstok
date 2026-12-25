"""`sanstok setup` with small stand-ins for the builders: order, going on after a stop, no network, no room, two at a time.
What the real builders make is tested by their own modules."""

from __future__ import annotations

import http.server
import io
import json
import threading
import urllib.error
import zipfile
from dataclasses import replace
from pathlib import Path

import pytest

from sanstok import cli, paths, setup


@pytest.fixture(autouse=True)
def empty(tmp_path, monkeypatch) -> Path:
    monkeypatch.setenv("SANSTOK_DATA", str(tmp_path / "data"))
    return tmp_path / "data"


class Builders:
    """Takes the place of every builder and notes what was made, in order."""

    def __init__(self, monkeypatch, empty: Path, tmp_path: Path):
        self.made: list[str] = []
        self.fails: dict[str, Exception] = {}
        self.forms = dict.fromkeys(setup.KEYS, 1)
        items = tuple(replace(i, make=self._maker(i), place=i.place if i.place is paths.data_dir else (lambda key=i.key: tmp_path / key),
                              form=lambda key=i.key: self.forms[key]) for i in setup.ITEMS)
        monkeypatch.setattr(setup, "ITEMS", items)
        monkeypatch.setattr(setup, "_BY_KEY", {i.key: i for i in items})

    def _maker(self, item: setup.Item):
        def make(say):
            say("working", 0.5)
            if item.key in self.fails:
                raise self.fails[item.key]
            self.made.append(item.key)
            for name in item.makes:
                path = setup._BY_KEY[item.key].place() / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f"{item.key} {len(self.made)}")
        return make

    def run(self, **how) -> tuple[list[str], setup.Report]:
        self.made.clear()
        report = setup.run(lambda *_: None, **how)
        return list(self.made), report


@pytest.fixture
def builders(monkeypatch, empty, tmp_path) -> Builders:
    return Builders(monkeypatch, empty, tmp_path)


def test_downloads_first_and_everything_after_what_it_is_made_from(builders):
    made, report = builders.run()
    assert report.ok and sorted(made) == sorted(setup.KEYS)
    for item in setup.ITEMS:
        assert all(made.index(needed) < made.index(item.key) for needed in item.needs)
    online = [setup._BY_KEY[key].online for key in made if key != "roots"]
    assert online == sorted(online, reverse=True)
    assert {s.state for s in setup.states()} == {"there"}


def test_a_second_run_makes_nothing(builders):
    builders.run()
    assert builders.run() == ([], setup.Report(kept=list(setup.KEYS)))


def test_it_goes_on_where_it_stopped(builders):
    builders.fails["corpus"] = KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        builders.run()
    builders.fails.clear()
    assert builders.run()[0] == ["corpus", "dictionary", "reader"]


def test_a_failure_stops_only_what_depends_on_it(builders):
    builders.fails["word_lists"] = RuntimeError("x")
    made, report = builders.run()
    assert set(report.failed) == {"word_lists", "roots", "dictionary"} and "reader" in made
    assert "RuntimeError" in report.failed["word_lists"].en and "Sources of the dictionary" in report.failed["dictionary"].en
    builders.fails.clear()
    assert builders.run()[0] == ["word_lists", "roots", "dictionary"]


@pytest.mark.parametrize("problem", [urllib.error.URLError("no route"), TimeoutError(), ConnectionResetError()])
def test_without_a_network_it_says_so_once_and_builds_what_it_can(builders, problem):
    builders.run()
    for item in setup.ITEMS:
        if item.online and item.key != "corpus_text" or item.key == "corpus":
            for name in item.makes:
                (item.place() / name).unlink()
    builders.fails["vidyut"] = problem
    made, report = builders.run()
    assert made == ["pages", "corpus", "reader"] and set(report.failed) == {"vidyut", "fonts", "word_lists", "dictionary"}
    assert "network" in report.failed["fonts"].en and "नेटवर्क" in report.failed["fonts"].hi


def test_what_was_made_from_something_older_is_made_again(builders, empty):
    builders.run()
    (empty / "corpus.db").write_text("rebuilt by hand")
    assert builders.run()[0] == ["dictionary", "reader"]
    builders.forms["reader"] = 2                   # the program now expects another shape
    assert builders.run()[0] == ["reader"]
    assert builders.run(again=["corpus"])[0] == ["corpus", "dictionary", "reader"]
    assert builders.run(again=["fonts"], only=["fonts"])[0] == ["fonts"]


def test_the_lists_of_the_program_are_left_alone(builders):
    """roots.tsv and nouns.txt are versioned files: new sources alone must not change them."""
    builders.run()
    assert builders.run(again=["word_lists"])[0] == ["word_lists", "dictionary"]
    assert "roots" in builders.run(again=["roots"])[0]


def test_data_put_there_in_another_way_is_kept(builders, empty):
    builders.run()
    (empty / setup.RECORD).unlink()
    (empty / "corpus.db").write_text("newer")
    assert builders.run()[0] == []


def test_the_real_builders_are_found_even_after_their_files_are_imported(monkeypatch, empty):
    from importlib import import_module
    made = []
    for key, module, name in (("word_lists", "dictionary.fetching", "fetch"), ("corpus", "corpus", "build"), ("dictionary", "dictionary.building", "build"), ("reader", "reader", "build"),
                              ("fonts", "writing.fonts", "build")):
        monkeypatch.setattr(import_module(f"sanstok.{module}"), name, lambda *_, key=key, **__: made.append(key))
        item = setup._BY_KEY[key]
        for _ in range(2):
            item.form()
            item.make(lambda *_: None)
    assert made == ["word_lists"] * 2 + ["corpus"] * 2 + ["dictionary"] * 2 + ["reader"] * 2 + ["fonts"] * 2


def test_too_little_room(builders, monkeypatch):
    monkeypatch.setattr(setup.shutil, "disk_usage", lambda _: type("Disk", (), {"free": 500 * setup.MB}))
    with pytest.raises(setup.SetupError, match="500 MB free"):
        builders.run()
    assert builders.made == []


def test_two_at_a_time(builders, empty):
    empty.mkdir()
    with setup._alone(empty), pytest.raises(setup.SetupError, match="already running"):
        builders.run()


# ------------------------------------------------------------------ the download that setup does itself

def _archive(**files: str) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, text in files.items():
            archive.writestr(name.replace("__", "/"), text)
    return out.getvalue()


@pytest.fixture
def served(monkeypatch):
    """A server on this computer that gives out one file. `give(data)` sets it and, unless told otherwise, the checksum to expect."""
    class Handler(http.server.BaseHTTPRequestHandler):
        data, said, status = b"", None, 200

        def do_GET(self):
            self.send_response(self.status)
            self.send_header("Content-Length", str(self.said or len(self.data)))
            self.end_headers()
            self.wfile.write(self.data)

        def log_message(self, *_):
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(setup, "VIDYUT", f"http://127.0.0.1:{server.server_port}/data.zip")

    def give(data: bytes, *, said: int | None = None, status: int = 200, checksum: str | None = None):
        import hashlib
        Handler.data, Handler.said, Handler.status = data, said, status
        monkeypatch.setattr(setup, "VIDYUT_SHA256", checksum or hashlib.sha256(data).hexdigest())
    yield give
    server.shutdown()
    server.server_close()


GOOD = {"prakriya__dhatupatha.tsv": "x", "kosha__padas.fst": "y", "kosha__registry.msgpack": "z"}


def _vidyut() -> setup.Report:
    return setup.run(lambda *_: None, only=["vidyut"])


def test_the_download_is_checked_and_recorded(served, empty):
    served(_archive(**GOOD))
    assert _vidyut().made == ["vidyut"]
    assert (empty / "vidyut/kosha/padas.fst").read_text() == "y"
    record = json.loads((empty / "vidyut/BUILD.json").read_text())
    assert record["licence"] == "MIT" and set(record["files"]) == {n.replace("__", "/") for n in GOOD}
    vidyut = setup._BY_KEY["vidyut"]
    assert setup.damaged(vidyut) == []
    (empty / "vidyut/kosha/padas.fst").write_text("spoilt")
    assert setup.damaged(vidyut) == ["vidyut/kosha/padas.fst"]


def test_a_bad_download_leaves_nothing_behind(served, empty):
    data = _archive(**GOOD)
    served(data, checksum="0" * 64)
    assert "incomplete or has changed" in _vidyut().failed["vidyut"].en
    served(data[:50], said=len(data))              # the connection breaks off
    assert not _vidyut().ok
    served(b"", status=404)
    assert "404" in _vidyut().failed["vidyut"].en
    served(_archive(**GOOD, **{"..__..__outside": "bad"}))
    assert not _vidyut().ok
    assert not (empty / "vidyut").exists() and not list(empty.glob("*.part")) and not (empty.parent / "outside").exists()
    served(data)
    assert _vidyut().ok


# ------------------------------------------------------------------ the command

def test_the_command(builders, capsys):
    assert cli.main(["setup"]) == 0
    said = capsys.readouterr().out
    assert "शब्दकोश" in said and "Dictionary" in said and "uv run sanstok serve" in said
    assert cli.main(["setup"]) == 0 and "Everything is already here" in capsys.readouterr().out
    builders.fails["vidyut"] = urllib.error.URLError("x")
    assert cli.main(["setup", "--again", "vidyut", "--only", "vidyut"]) == 2
    assert "✗" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        cli.main(["setup", "--only", "everything"])


def test_the_pages_are_built_again_when_their_source_changes(tmp_path, monkeypatch):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.ts").write_text("1")
    monkeypatch.setattr(setup, "_frontend", lambda: tmp_path)
    before = setup._pages_source()
    assert setup._pages_source() == before
    (tmp_path / "src" / "b.ts").write_text("2")
    assert setup._pages_source() != before


def test_the_pages_say_what_they_need(tmp_path, monkeypatch):
    monkeypatch.setattr(setup, "_frontend", lambda: tmp_path / "gone")
    with pytest.raises(setup.SetupError, match="not here"):
        setup._pages(lambda *_: None)
    monkeypatch.setattr(setup, "_frontend", lambda: tmp_path)
    monkeypatch.setattr(setup.shutil, "which", lambda _: None)
    with pytest.raises(setup.SetupError, match=r"Node\.js"):
        setup._pages(lambda *_: None)

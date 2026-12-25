"""The command line, and the server as a program of its own."""

from __future__ import annotations

import io
import os
import re
import socket
import subprocess
import sys
import time

import httpx
import pytest

from sanstok import cli

from .conftest import RIGHT, WRONG, needs_data

SECRET = "गूढम्"


def both(text: str) -> bool:
    return bool(re.search("[\u0900-\u097f]", text) and re.search("[a-z]{3}", text))


@needs_data
def test_a_word(capsys):
    assert cli.main(["word", "गच्छति", "--limit", "1"]) == 0
    said = capsys.readouterr().out
    assert "गम्" in said and "to go" in said and "जाना" in said and "अगच्छत्" in said and "गत्वा" in said
    assert cli.main(["word", "xqxqxqxq"]) in (0, 1) and both(capsys.readouterr().out)


@needs_data
def test_a_file(tmp_path, capsys, monkeypatch):
    path = tmp_path / "a.txt"
    path.write_text(f"{RIGHT}\n{WRONG}", encoding="utf-8")
    assert cli.main(["check", str(path)]) == 1
    said = capsys.readouterr().out
    assert re.search(r"^2:\d+ ", said, re.MULTILINE) and "गलती · error" in said and both(said)
    path.write_text(RIGHT, encoding="utf-8")
    assert cli.main(["check", str(path)]) == 0
    monkeypatch.setattr(sys, "stdin", io.StringIO(RIGHT))
    assert cli.main(["check", "-"]) == 0
    capsys.readouterr()
    assert cli.main(["check", str(tmp_path / "none.txt")]) == 2 and both(capsys.readouterr().err)
    path.write_bytes(b"\xff\xfe\x00x")
    assert cli.main(["check", str(path)]) == 2


def test_place_in_a_file():
    text = "एकम्\nद्वे त्रीणि"
    assert [cli._place(text, i) for i in (0, 4, 5, text.index("त्री"))] == ["1:1", "1:5", "2:1", "2:6"]


def test_without_data_it_says_what_to_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SANSTOK_DATA", str(tmp_path))
    from sanstok import dictionary

    def missing(*_, **__):
        dictionary.store.paths.need("dictionary.db")
    monkeypatch.setattr(dictionary, "search", missing)
    assert cli.main(["word", "deva"]) == 2
    said = capsys.readouterr().err
    assert "uv run sanstok setup" in said and both(said)


def test_doctor_on_an_empty_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SANSTOK_DATA", str(tmp_path))
    monkeypatch.setattr(cli, "_parts", dict)       # opening every part is tested with the server
    assert cli.main(["doctor"]) == 1
    said = capsys.readouterr().out
    assert said.count("नहीं है · missing") == 7 and "uv run sanstok setup" in said


def test_doctor_names_bad_lesson_files(monkeypatch, capsys):
    from sanstok import learn
    from sanstok.learn.loading import Problem
    assert cli._bad_lessons() == 0 and capsys.readouterr().out == ""
    monkeypatch.setattr(learn, "problems", lambda: [Problem(file="A01.yaml", place="A01-3", message="no answer")])
    assert cli._bad_lessons() == 1
    said = capsys.readouterr().out
    assert "A01.yaml A01-3: no answer" in said and both(said)


def test_ports_and_frontends_are_checked(capsys):
    for wrong in (["--port", "80"], ["--port", "x"], ["--port", "70000"]):
        with pytest.raises(SystemExit):
            cli.main(["serve", *wrong])
    capsys.readouterr()
    assert cli.main(["serve", "--frontend", "https://evil.example"]) == 2 and both(capsys.readouterr().err)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@needs_data
def test_the_server_itself(tmp_path):
    """Started as a person starts it: it listens on this computer only, answers at once, and writes nothing private to its log."""
    port, log = _free_port(), tmp_path / "log"
    with log.open("w") as out:
        server = subprocess.Popen([sys.executable, "-m", "sanstok.cli", "serve", "--port", str(port)], stdout=out, stderr=out, env=os.environ | {"SANSTOK_USER": str(tmp_path / "me")})
    try:
        base, start, health = f"http://127.0.0.1:{port}/api/v1", time.monotonic(), None
        while health is None:
            assert time.monotonic() - start < 20 and server.poll() is None
            try:
                health = httpx.get(f"{base}/health", timeout=1).json()
            except httpx.TransportError:
                time.sleep(0.05)
        assert health["status"] == "starting"      # it answers before everything is open
        listening = [line.split()[1] for name in ("tcp", "tcp6") for line in open(f"/proc/net/{name}") if line.split()[3] == "0A"]
        assert [a for a in listening if a.endswith(f":{port:04X}")] == [f"0100007F:{port:04X}"]
        assert httpx.post(f"{base}/pieces", json={"title": SECRET, "text": SECRET}).status_code == 201
        assert httpx.get(f"{base}/dictionary/search", params={"q": SECRET}, timeout=30).status_code == 200
        assert httpx.get(f"{base}/settings", headers={"host": "evil.example"}).status_code == 403
        assert httpx.post(f"{base}/check", json={"text": SECRET, "x": SECRET}).status_code == 422
        assert "server" not in httpx.get(f"{base}/health").headers
    finally:
        server.terminate()
        server.wait(15)
    said = log.read_text(encoding="utf-8")
    assert both(said) and SECRET not in said and "%E0" not in said and "Traceback" not in said

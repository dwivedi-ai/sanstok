"""Starting in the background, parts that are missing or broken, and requests at the same time."""

from __future__ import annotations

import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from sanstok import paths
from sanstok.api import create_app
from sanstok.api import parts as opening
from sanstok.contracts import Bi

from .conftest import FRONTEND, HERE, RIGHT, Client, needs_data, said


@pytest.fixture
def fresh(monkeypatch):
    """Nothing is open yet; afterwards everything is as before."""
    before = opening.parts._parts
    opening.parts.forget()
    monkeypatch.setattr(opening, "TRY_AGAIN_AFTER", 0.0)
    yield
    opening.parts._parts = before


def _state(client, name: str) -> str:
    return next(p["state"] for p in client.get("/health").json()["parts"] if p["name"] == name)


def test_health_answers_while_a_part_is_opening(fresh, monkeypatch):
    go_on = threading.Event()
    slow = {name: (Bi(hi="धीमा", en="slow"), go_on.wait if name == "library" else lambda: None) for name in opening.OPENING}
    monkeypatch.setattr(opening, "OPENING", slow)
    with Client(create_app([FRONTEND]), base_url=HERE) as client, ThreadPoolExecutor(2) as pool:
        start = time.monotonic()
        health = client.get("/health").json()
        assert time.monotonic() - start < 1 and health["status"] == "starting" and _state(client, "library") == "opening"
        waiting = pool.submit(client.get, "/library/tags")
        assert client.post("/pieces", json={"title": "एका"}).status_code == 201      # writing does not wait
        assert not waiting.done()
        go_on.set()
        assert waiting.result(5).status_code == 200
        deadline = time.monotonic() + 5
        while client.get("/health").json()["status"] != "ready":
            assert time.monotonic() < deadline
            time.sleep(0.02)


def test_a_broken_part_does_not_stop_the_others(client, fresh, monkeypatch, caplog):
    import sanstok.library

    def broken(*_, **__):
        raise RuntimeError("गूढम्")
    monkeypatch.setattr(sanstok.library, "rules", broken)
    reply = client.get("/library/rules")
    assert reply.status_code == 503 and said(reply)["code"] == "part.unavailable" and reply.headers["retry-after"]
    assert _state(client, "library") == "failed" and client.get("/health").json()["status"] == "limited"
    assert client.get("/text/readings?q=namaste").status_code == 200 and client.get("/templates").status_code == 200
    assert "गूढम्" not in caplog.text
    monkeypatch.undo()
    monkeypatch.setenv("SANSTOK_USER", str(paths.user_dir()))
    monkeypatch.setattr(opening, "TRY_AGAIN_AFTER", 0.0)
    assert client.get("/library/rules").status_code == 200              # it is tried again


def test_a_part_that_cannot_be_imported(client, fresh, monkeypatch):
    monkeypatch.setitem(sys.modules, "sanstok.composer", None)          # what import finds for a file with an error
    opening.part.cache_clear()
    reply = client.post("/compose/changes", json={"sentence": RIGHT})
    assert reply.status_code == 503 and said(reply)["code"] == "part.unavailable"
    assert client.get("/library/tags").status_code == 200


def test_routes_that_cannot_be_loaded(monkeypatch):
    monkeypatch.setitem(sys.modules, "sanstok.api.routes.learn", None)
    with Client(create_app(warm=False), base_url=HERE) as client:
        for url in ("/lessons", "/lessons/A01", "/review"):
            assert said(client.get(url))["code"] == "part.unavailable"
        assert client.get("/settings").status_code == 200


def test_missing_data_says_what_to_run_and_heals(client, fresh, monkeypatch, tmp_path):
    before = os.environ.get("SANSTOK_DATA")
    monkeypatch.setenv("SANSTOK_DATA", str(tmp_path / "empty"))
    for url in ("/dictionary/search?q=deva", "/words/deva.n"):
        reply = client.get(url)
        assert reply.status_code == 503 and said(reply)["code"] == "data.missing"
        assert all("uv run sanstok setup" in text for text in said(reply)["message"].values())
    health = client.get("/health").json()
    assert health["status"] == "limited" and {d["state"] for d in health["data"] if d["key"] not in ("roots", "pages")} == {"missing"}
    assert client.post("/pieces", json={"title": "एका"}).status_code == 201 and client.get("/library/rules").status_code == 200
    assert client.get("/lessons").status_code in (200, 503)
    if needs_data.args[0]:
        return
    monkeypatch.setenv("SANSTOK_DATA", before) if before else monkeypatch.delenv("SANSTOK_DATA")
    assert client.get("/words/deva.n").status_code == 200


@needs_data
def test_many_requests_at_once_give_the_same_as_one_by_one(client):
    asked = [("GET", f"/words/{w}", None) for w in ("gam.v1", "deva.n", "kf.v8", "mitra.n", "BU.v1", "mahat.adj", "tad.pron")]
    asked += [("GET", f"/dictionary/search?q={q}", None) for q in ("गच्छति", "namaste", "पानी", "water")]
    asked += [("POST", "/read/words", {"text": t}) for t in ("रामो वनं गच्छति।", "अहं प्रतिदिनं विद्यालयं गच्छामि।", "सा जलं पिबति।")]
    asked += [("POST", "/compose/changes", {"sentence": "बालकः फलं खादति।"}), ("POST", "/check", {"text": RIGHT}), ("GET", "/library/rules?level=1", None)]

    def ask(one):
        method, url, body = one
        reply = client.request(method, url, json=body) if body else client.request(method, url)
        return reply.status_code, reply.json()
    alone = [ask(one) for one in asked]
    assert {status for status, _ in alone} == {200}
    with ThreadPoolExecutor(8) as pool:
        for _ in range(3):
            assert list(pool.map(ask, asked)) == alone


@needs_data
def test_the_learner_at_two_windows(client):
    """Answers, words and lessons from several requests at once: every one is kept."""
    words = ["gam.v1", "deva.n", "mitra.n", "jala.n", "vana.n", "nadI.n", "grAma.n", "paW.v1"]
    with ThreadPoolExecutor(8) as pool:
        saved = [pool.submit(client.put, f"/words/{w}/practice") for w in words]
        graded = [pool.submit(client.post, "/exercises/grade", json={"exercise_id": "A01-8", "answer": "सदा पठामि"}) for _ in range(12)]
        seen = [pool.submit(client.get, "/progress") for _ in range(8)]
        assert {f.result().status_code for f in [*saved, *graded, *seen]} == {200}
    assert {w["id"] for w in client.get("/progress/words").json()["saved"]} == set(words)
    assert next(s for s in client.get("/progress").json()["skills"] if s["id"] == "tense.lat.1.s")["seen"] == 12


@needs_data
def test_saving_does_not_wait_for_a_long_check(client, piece, monkeypatch):
    import sanstok.checker
    client.post("/check", json={"text": RIGHT})
    go_on, real = threading.Event(), sanstok.checker.check

    def slow(*args, **named):
        go_on.wait(10)
        return real(*args, **named)
    monkeypatch.setattr(sanstok.checker, "check", slow)
    with ThreadPoolExecutor(4) as pool:
        checks = [pool.submit(client.post, "/check", json={"text": RIGHT}) for _ in range(4)]
        try:
            start = time.monotonic()
            assert client.put(f"/pieces/{piece['id']}", json=piece | {"text": "नवम्"}).status_code == 200
            assert client.get("/health").status_code == 200 and time.monotonic() - start < 2
            assert not any(c.done() for c in checks)
        finally:
            go_on.set()
        assert {c.result(10).status_code for c in checks} == {200}

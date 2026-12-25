"""Timed pieces: no help while the clock runs, marks afterwards, and no text lost whenever it is stopped."""

from __future__ import annotations

from datetime import timedelta

import pytest

from sanstok.api import alone
from sanstok.writing import store

from .conftest import RIGHT, WRONG, needs_data, said

HELP = [("/check", {"text": RIGHT}), ("/read", {"text": RIGHT}), ("/read/words", {"text": RIGHT}), ("/compose/advice", {"text": RIGHT, "cursor": 0}),
        ("/compose/changes", {"sentence": RIGHT}), ("/compose/changes/apply", {"sentence": RIGHT, "change_id": "past"}), ("/compose/build", {"spec": {"verb": "gam.v1"}}),
        ("/compose/insert", {"text": RIGHT, "cursor": 0, "entry_id": "gam.v1", "features": {"pos": "v"}})]


@pytest.fixture
def clock(monkeypatch):
    """Moves the time of the pieces and of the API alike."""
    real, moved = store.now, [timedelta()]

    class Later(alone.datetime):
        @classmethod
        def now(cls, tz=None):
            return super().now(tz) + moved[0]
    monkeypatch.setattr(store, "now", lambda: real() + moved[0])
    monkeypatch.setattr(alone, "datetime", Later)

    def forward(**time):
        moved[0] += timedelta(**time)
    return forward


@pytest.fixture
def running(client) -> dict:
    return client.post("/samples", json={"title": "अद्य", "minutes": 15}).json()


@needs_data
def test_no_help_until_it_ends(client, running):
    assert 0 < running["seconds_left"] <= 900 and client.get("/samples/running").json()["running"]["sample"] == running["sample"]
    for url, body in HELP:
        reply = client.post(url, json=body)
        assert reply.status_code == 423 and said(reply)["code"] == "alone.running", url
    assert client.get("/words/gam.v1").status_code == 200              # the page hides the dictionary; the server need not
    assert client.get("/home").json()["next_step"]["kind"] == "sample_running"
    assert said(client.post("/samples", json={}))["code"] == "sample.running"
    client.post(f"/samples/{running['piece']['id']}/end", json={"text": RIGHT})
    for url, body in HELP:
        assert client.post(url, json=body).status_code != 423, url


@needs_data
def test_the_three_numbers(client, running, clock):
    clock(minutes=2)
    text = f"{RIGHT} {WRONG}"
    ended = client.post(f"/samples/{running['piece']['id']}/end", json={"text": text}).json()
    assert ended["words"] == 4 and 1.9 <= ended["words_per_minute"] <= 2.1 and not ended["late"]
    assert 0 < ended["accuracy"] < 1 and ended["range"]
    assert client.get(f"/pieces/{running['piece']['id']}").json()["text"] == text
    assert client.get("/progress").json()["samples"] == [ended] == client.get("/samples").json()
    assert client.get("/samples/running").json() == {"running": None}


def test_text_sent_after_the_end_is_kept(client, running):
    url = f"/samples/{running['piece']['id']}/end"
    first = client.post(url, json={"text": "एकम्"}).json()
    again = client.post(url, json={"text": "एकम् द्वे त्रीणि"}).json()
    assert again["words"] == first["words"] == 1   # the measure stands
    assert client.get(f"/pieces/{running['piece']['id']}").json()["text"] == "एकम् द्वे त्रीणि"


@needs_data
def test_only_what_was_written_in_time_counts(client, running, clock):
    piece = running["piece"]
    piece = client.put(f"/pieces/{piece['id']}", json=piece | {"text": RIGHT}).json()
    clock(minutes=30)
    late = client.post(f"/samples/{piece['id']}/end", json={"text": f"{RIGHT} {WRONG} {WRONG}"}).json()
    assert late["late"] and late["words"] == 2 and late["accuracy"] == 1.0
    assert client.get(f"/pieces/{piece['id']}").json()["text"].count(WRONG) == 2


def test_a_forgotten_piece_is_closed(client, running, clock):
    client.put(f"/pieces/{running['piece']['id']}", json=running["piece"] | {"text": "एकम् द्वे"})
    clock(minutes=20)
    assert client.get("/samples").json() == []     # the page may still be open: wait for it
    clock(minutes=10)
    found = client.get("/samples").json()
    assert [(s["words"], s["late"]) for s in found] == [(2, True)]


def test_a_checker_that_fails_can_mark_later(client, running, monkeypatch):
    import sanstok.checker

    def broken(*_, **__):
        raise RuntimeError("गूढम्")
    with monkeypatch.context() as patch:
        patch.setattr(sanstok.checker, "check", broken)
        ended = client.post(f"/samples/{running['piece']['id']}/end", json={"text": RIGHT}).json()
        assert ended["words"] == 2 and ended["accuracy"] is None
    assert client.get("/samples").json()[0]["accuracy"] == 1.0


@needs_data
def test_later_marks_are_for_what_was_written_alone(client, running, monkeypatch):
    import sanstok.checker
    url = f"/pieces/{running['piece']['id']}"
    with monkeypatch.context() as patch:
        patch.setattr(sanstok.checker, "check", lambda *_, **__: 1 / 0)
        client.post(f"/samples/{running['piece']['id']}/end", json={"text": WRONG})
    client.put(url, json=client.get(url).json() | {"text": RIGHT})                 # corrected afterwards, with help
    assert client.get("/samples").json()[0]["accuracy"] < 1


def test_the_same_end_sent_twice_leaves_newer_text_alone(client, running):
    url, piece = f"/samples/{running['piece']['id']}/end", f"/pieces/{running['piece']['id']}"
    client.post(url, json={"text": "एकम्"})
    client.put(piece, json=client.get(piece).json() | {"text": "एकम् द्वे"})
    client.post(url, json={"text": "एकम्"})
    assert client.get(piece).json()["text"] == "एकम् द्वे"


def test_the_clock_cannot_be_left_by_changing_the_kind(client, running):
    saved = client.put(f"/pieces/{running['piece']['id']}", json=running["piece"] | {"kind": "essay", "text": "एकम्"})
    assert saved.json()["kind"] == "sample" and client.get("/samples/running").json()["running"]


@needs_data
def test_the_next_one_is_due_after_two_weeks(client, running, monkeypatch):
    client.post(f"/samples/{running['piece']['id']}/end", json={"text": RIGHT})
    assert not client.get("/home").json()["sample_due"]
    from sanstok.api.routes import general

    class Later(general.datetime):
        @classmethod
        def now(cls, tz=None):
            return super().now(tz) + timedelta(days=14)
    monkeypatch.setattr(general, "datetime", Later)
    assert client.get("/home").json()["sample_due"]


def test_what_is_not_a_timed_piece(client, piece):
    assert client.post(f"/samples/{piece['id']}/end", json={}).status_code == 404

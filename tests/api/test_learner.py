"""A learner's first day, from opening the program to a package that lasts. Nothing leaves the computer meanwhile."""

from __future__ import annotations

import socket
from pathlib import Path

import pytest

from .conftest import MENDED, WRONG, needs_data
from .examples import answer_to

LOCAL = ("127.0.0.1", "::1", "localhost")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    real = socket.socket.connect

    def connect(self, address):
        assert self.family == socket.AF_UNIX or address[0] in LOCAL, "a request to another computer"
        return real(self, address)
    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "getaddrinfo", lambda host, *_, **__: pytest.fail("a name was looked up") if host not in LOCAL else [])


@needs_data
def test_a_first_day(client, private_folder):
    def get(url):
        reply = client.get(url)
        assert reply.status_code == 200, (url, reply.text[:300])
        return reply.json()

    def post(url, body=None, method="POST"):
        reply = client.request(method, url, json=body) if body is not None else client.request(method, url)
        assert reply.status_code in (200, 201), (url, reply.text[:300])
        return reply.json()

    # opens the app for the first time and chooses the language
    assert get("/home")["next_step"]["kind"] == "first_start"
    post("/settings", {"language": "hi", "started": True, "author": "छात्रा"}, "PATCH")
    step = get("/home")["next_step"]
    assert (step["kind"], step["target"]) == ("lesson", "A01")

    # does lesson A01 to the end: every step can be shown, every exercise is answered
    outcomes = []
    for part in get("/lessons/A01")["steps"]:
        if part["table"]:
            get(f"/words/{part['table']['entry']}/tables/{part['table']['table']}")
        if part["rule"]:
            get(f"/library/rules/{part['rule']}")
        if part["passage"]:
            get(f"/library/passages/{part['passage']}")
        if exercise := part["exercise"]:
            answer = "अहं पठामि। अद्य अहं लिखामि।" if exercise["kind"] == "free_write" else answer_to(exercise)
            found = post("/exercises/grade", {"exercise_id": exercise["id"], "answer": answer})
            assert found["outcome"] in ("right", "saved"), (exercise["id"], answer, found)
            outcomes.append(found["outcome"])
    assert len(outcomes) > 8
    wrong = post("/exercises/grade", {"exercise_id": "A01-8", "answer": "सदा पठति"})
    assert wrong["outcome"] in ("nearly", "not_yet") and wrong["graded"]["expected"]
    progress = post("/lessons/A01/complete")
    assert progress["lessons_done"] == ["A01"] and progress["next_lesson"] == "A02"
    assert get("/lessons")["stages"][0]["lessons"][0]["state"] == "done" and get("/home")["next_step"]["target"] == "A02"

    # looks up a word, opens its family and one table, asks how a form was made, saves the word
    hit = get("/dictionary/search?q=गच्छति")["hits"][0]
    assert hit["entry"]["id"] == "gam.v1" and hit["matched"] == "form"
    panel = get(f"/words/{hit['entry']['id']}")
    past = next(b for b in panel["family"]["transformations"] if b["id"] == "lan")
    assert past["sample"]["text"]["deva"] == "अगच्छत्"
    assert len(get(f"/words/gam.v1/tables/{past['table']}")["rows"]) == 3
    assert post("/words/gam.v1/explain", {"features": past["sample"]["features"]})["steps"]
    post("/words/gam.v1/practice", method="PUT")
    assert get("/words/gam.v1")["in_practice"]

    # writes three sentences, puts in a word with one click, checks, looks at the mistake, uses the fix
    piece = post("/pieces", {"kind": "journal", "title": "अद्य"})
    first = "अद्य अहं गच्छामि।"
    added = post("/compose/insert", {"text": first, "cursor": first.index("गच्छामि"), "entry_id": "grAma.n",
                                     "features": {"pos": "n", "gender": "m", "case": 2, "number": 1}})
    assert added["result"] in ("अद्य अहं ग्रामं गच्छामि।", "अद्य अहं ग्रामम् गच्छामि।")
    text = f"{added['result']} {WRONG} सा जलं पिबति।"
    piece = post(f"/pieces/{piece['id']}", piece | {"text": text}, "PUT")
    checked = post("/check", {"text": text})
    marks = [d for d in checked["diagnostics"] if d["level"] == "error"]
    assert not checked["ok"] and marks and all(text[d["start"]:d["end"]] for d in marks)
    at = text.index(WRONG)
    mark = next(d for d in marks if at <= d["start"] < at + len(WRONG) and d["fixes"])
    post("/mistakes", {"diagnostic": mark, "sentence": WRONG})
    fixed = {_applied(text, fix["edits"]) for fix in mark["fixes"]}
    text = next(t for t in fixed if MENDED in t)
    assert post("/check", {"text": text})["ok"]
    piece = post(f"/pieces/{piece['id']}", piece | {"text": text}, "PUT")
    assert piece["version"] == 3 and get("/home")["continue_piece"]["id"] == piece["id"]

    # finishes and exports
    assert not next(x for x in get(f"/pieces/{piece['id']}/readiness")["lines"] if x["field"] == "translation_hi")["filled"]
    piece = post(f"/pieces/{piece['id']}", piece | {"translation_hi": "आज मैं गाँव जाता हूँ।"}, "PUT")
    assert post(f"/pieces/{piece['id']}/finish", {})["status"] == "finished"
    made = post(f"/pieces/{piece['id']}/export", {})
    folder = Path(made["folder"])
    assert folder.is_relative_to(private_folder) and made["damaged"] == [] and made["without_pdf"] is None
    assert (folder / "text.txt").read_text(encoding="utf-8") == text and "छात्रा" in (folder / "complete.txt").read_text(encoding="utf-8")
    assert [p["status"] for p in get("/pieces")] == ["finished"]


def _applied(text: str, edits: list[dict]) -> str:
    for edit in sorted(edits, key=lambda e: e["start"], reverse=True):
        text = text[:edit["start"]] + edit["text"] + text[edit["end"]:]
    return text


@needs_data
def test_the_next_days(client):
    """Cards come back, a right answer sends them on, a second answer the same day is refused, and the day has an end."""
    from .examples import _make_due
    client.post("/lessons/A01/complete")
    client.put("/words/deva.n/practice")
    assert client.get("/review").json()["done"]
    known = {}
    _make_due(client, known)
    left, seen = client.get("/review?n=1").json(), 0
    while not left["done"]:
        card = left["cards"][0]
        reply = client.post(f"/review/{card['id']}", json={"exercise_id": card["exercise"]["id"], "answer": answer_to(card["exercise"])}).json()
        if reply["outcome"] == "you_decide":
            assert not reply["recorded"] and reply["card"] is None
            reply = client.post(f"/review/{card['id']}/settle", json={"exercise_id": card["exercise"]["id"], "graded": reply["graded"], "same": True}).json()
        assert reply["recorded"] and reply["outcome"] == "right" and reply["card"]["due"] > card["due"], (card, reply)
        again = client.post(f"/review/{card['id']}", json={"exercise_id": card["exercise"]["id"], "answer": answer_to(card["exercise"])})
        assert again.status_code == 409 and again.json()["error"]["code"] == "card.not_due"
        left, seen = client.get("/review?n=1").json(), seen + 1
        assert reply["due"] == left["due"] and seen < 40
    assert seen > 3 and left["message"]["en"] == "Done for today."


@needs_data
def test_placement_from_the_first_question_to_the_start(client):
    items = client.get("/placement").json()["items"]
    results = {}
    for item in items:
        exercise = item["exercise"]
        if exercise["kind"] != "free_write":
            reply = client.post("/placement/grade", json={"item_id": exercise["id"], "answer": answer_to(exercise)}).json()
            assert reply["outcome"] == "right" and not reply["recorded"], exercise["id"]
            results[exercise["id"]] = True
    lesson = client.post("/placement/suggest", json={"results": results}).json()["lesson"]
    assert lesson > "A01"
    assert client.post("/placement/begin", json={"lesson": lesson}).json()["next_lesson"] == lesson
    assert client.get("/progress").json()["skills"] == []


def test_a_folder_that_cannot_be_written_is_not_an_unknown_error(client, private_folder):
    private_folder.mkdir(exist_ok=True)
    private_folder.chmod(0o500)
    try:
        for reply in (client.post("/lessons/A01/complete"), client.put("/words/gfha.n/practice", json={"on": True}), client.patch("/settings", json={"author": "क"}),
                      client.post("/placement/begin", json={"lesson": "A02"}), client.post("/pieces", json={"text": "अ"})):
            assert reply.status_code == 507 and reply.json()["error"]["code"] == "storage.failed", reply.url
    finally:
        private_folder.chmod(0o700)

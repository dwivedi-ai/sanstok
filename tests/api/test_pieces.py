"""The person's writing: nothing is lost, whatever happens at the same time, and nothing is written outside their folders."""

from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from .conftest import said


def test_saving_twice_from_an_old_copy_loses_nothing(client, piece, private_folder):
    mine = client.put(f"/pieces/{piece['id']}", json=piece | {"text": "एकम्"})
    assert mine.status_code == 200 and mine.json()["version"] == 2
    other = client.put(f"/pieces/{piece['id']}", json=piece | {"text": "द्वे"})      # still version 1
    assert other.status_code == 409 and said(other)["code"] == "piece.changed_elsewhere"
    assert client.get(f"/pieces/{piece['id']}").json()["text"] == "एकम्"
    kept = [p.read_text(encoding="utf-8") for p in (private_folder / "pieces" / piece["id"]).glob("not-merged-*")]
    assert kept == ["द्वे"]


def test_the_same_save_again_is_no_conflict(client, piece):
    """Automatic saving may repeat itself after a lost answer."""
    first, again = (client.put(f"/pieces/{piece['id']}", json=piece | {"text": "एकम्"}) for _ in range(2))
    assert first.status_code == again.status_code == 200 and first.json() == again.json()


def test_many_saves_at_once(client, piece):
    texts = [f"वाक्यम् {n}।" for n in range(12)]
    with ThreadPoolExecutor(6) as pool:
        replies = list(pool.map(lambda t: client.put(f"/pieces/{piece['id']}", json=piece | {"text": t}), texts))
    assert sorted({r.status_code for r in replies}) == [200, 409] and sum(r.status_code == 200 for r in replies) == 1
    folder = Path(os.environ["SANSTOK_USER"]) / "pieces" / piece["id"]
    found = {client.get(f"/pieces/{piece['id']}").json()["text"]} | {p.read_text(encoding="utf-8") for p in folder.glob("not-merged-*")}
    assert found == set(texts)                     # every one of the twelve texts still exists


def test_history_and_restore(client, piece):
    url = f"/pieces/{piece['id']}"
    client.put(url, json=piece | {"text": "नवम्"})
    assert [v["version"] for v in client.get(f"{url}/versions").json()] == [2, 1]
    assert client.get(f"{url}/versions/1").json()["text"] == piece["text"]
    back = client.post(f"{url}/versions/1/restore").json()
    assert back["version"] == 3 and back["text"] == piece["text"]
    assert client.get(f"{url}/versions/2").json()["text"] == "नवम्"
    assert client.get(f"{url}/versions/9").status_code == 404


def test_trash_and_back(client, piece):
    trash = client.delete(f"/pieces/{piece['id']}").json()
    assert [(t["id"], t["where"], t["title"]) for t in trash] == [(piece["id"], "trash", piece["title"])] == [(t["id"], t["where"], t["title"]) for t in client.get("/trash").json()]
    assert client.get("/pieces").json() == [] and client.get(f"/pieces/{piece['id']}").status_code == 404
    assert client.post(f"/trash/{piece['id']}/restore").json() == piece
    assert client.get("/trash").json() == []


def test_search_and_sort(client):
    for kind, title, text in (("letter", "पत्रम्", "मम मित्रम्।"), ("essay", "Aranya", "अरण्ये वृक्षाः सन्ति।"), ("journal", "अद्य", "Prātaḥ वृक्षम् अपश्यम्।")):
        client.post("/pieces", json={"kind": kind, "title": title, "text": text})

    def titles(query=""):
        return [p["title"] for p in client.get(f"/pieces?{query}").json()]
    assert titles("sort=title") == ["Aranya", "अद्य", "पत्रम्"]
    assert set(titles("q=वृक्ष")) == {"Aranya", "अद्य"} and titles("q=pratah वृक्ष") == ["अद्य"] and titles("q=ARANYA") == ["Aranya"]
    assert titles("kind=letter") == ["पत्रम्"] and titles("status=finished") == [] and len(titles("status=draft")) == 3
    card = client.get("/pieces?kind=letter").json()[0]
    assert card["words"] == 2 and card["start"] == "मम मित्रम्।" and "text" not in card


def test_new_pieces_take_name_and_place_from_the_settings(client):
    client.patch("/settings", json={"author": "लेखिका", "place": "काशी"})
    assert client.post("/pieces", json={}).json()["author"] == "लेखिका"
    own = client.post("/pieces", json={"author": "अन्यः"}).json()
    assert (own["author"], own["place"], own["version"], own["kind"], own["licence"]) == ("अन्यः", "काशी", 1, "journal", "")


def test_the_id_must_be_the_same_in_both_places(client, piece):
    other = client.post("/pieces", json={"title": "अन्या"}).json()
    assert said(client.put(f"/pieces/{other['id']}", json=piece))["code"] == "piece.other_id"


@pytest.mark.parametrize("name", ["..", "%2e%2e", "..%2f..%2fetc", "%2Fetc%2Fpasswd", ".lock", "a%00b", "a%5Cb", "x" * 300, "%20", "..%5c..", "~"])
def test_ids_cannot_leave_the_folder(client, private_folder, name):
    (private_folder.parent / "outside").mkdir(parents=True)
    for method, url in (("GET", f"/pieces/{name}"), ("DELETE", f"/pieces/{name}"), ("GET", f"/pieces/{name}/versions"), ("POST", f"/trash/{name}/restore"),
                        ("POST", f"/pieces/{name}/finish")):
        reply = client.request(method, url, **({"json": {}} if method == "POST" else {}))
        assert reply.status_code in (400, 404, 405), (method, url, reply.status_code)
        said(reply)
    assert (private_folder.parent / "outside").is_dir()


def test_a_link_out_of_the_folder_is_not_followed(client, piece, private_folder, tmp_path):
    (tmp_path / "secret").mkdir()
    (tmp_path / "secret" / "text.txt").write_text("गूढम्", encoding="utf-8")
    (private_folder / "pieces" / "2026-01-01-link").symlink_to(tmp_path / "secret")
    assert client.get("/pieces/2026-01-01-link").status_code == 400
    assert [p["id"] for p in client.get("/pieces").json()] == [piece["id"]]


# ------------------------------------------------------------------ finish and preserve

def test_finishing_shows_what_is_missing(client):
    empty = client.post("/pieces", json={"title": "रिक्ता"}).json()
    page = client.get(f"/pieces/{empty['id']}/readiness").json()
    assert {x["field"]: x["filled"] for x in page["lines"]}["title"] and not page["lines"][0]["filled"] and page["lines"][0]["needed"]
    reply = client.post(f"/pieces/{empty['id']}/finish", json={})
    assert reply.status_code == 422 and said(reply)["code"] == "piece.empty"


def test_the_licence_must_be_on_the_list(client, piece):
    url = f"/pieces/{piece['id']}/finish"
    assert said(client.post(url, json={"licence": "do what you like"}))["code"] == "licence.unknown"
    known = client.get("/licences").json()[0]["id"]
    done = client.post(url, json={"licence": known}).json()
    assert (done["status"], done["licence"]) == ("finished", known)
    assert client.get(f"/pieces/{piece['id']}/readiness").json()["cautions"]


@pytest.fixture
def home(tmp_path, monkeypatch) -> Path:
    folder = tmp_path / "home"
    for name in ("Documents", ".ssh", ".config"):
        (folder / name).mkdir(parents=True)
    monkeypatch.setenv("HOME", str(folder))
    return folder


def test_a_folder_may_be_chosen_for_the_package(client, piece, home, private_folder):
    for asked, where in (("", private_folder / "packages"), ("~/Documents", home / "Documents"), (str(home / "Documents" / "new"), home / "Documents" / "new")):
        made = client.post(f"/pieces/{piece['id']}/export", json={"folder": asked})
        assert made.status_code == 200, made.text
        made = made.json()
        assert Path(made["folder"]).parent == where and made["damaged"] == [] and "text.txt" in made["files"]
        assert (Path(made["folder"]) / "text.txt").read_text(encoding="utf-8") == piece["text"]


def test_bad_places_for_a_package(client, piece, home, private_folder, tmp_path):
    (home / "link").symlink_to("/etc")
    (home / "hidden-link").symlink_to(home / ".ssh")
    (home / "file").write_text("x")
    before = sorted(home.rglob("*"))
    bad = ["/etc", "/", "/tmp", "relative", "../up", "~", "~root", "~/.ssh", "~/.config/autostart", "~/Documents/../.ssh", "~/link", "~/hidden-link", "~/file", "~/no/such/place",
           "/proc/self/cwd", "/dev/shm", "/media", str(tmp_path), str(private_folder / "pieces"), str(private_folder / "pieces" / piece["id"]), str(private_folder / "trash"),
           "~/Documents\0/x", "file:///etc", "$HOME/Documents"]
    for folder in bad:
        reply = client.post(f"/pieces/{piece['id']}/export", json={"folder": folder})
        assert reply.status_code == 422 and said(reply)["code"] == "export.bad_folder", (folder, reply.text)
        if folder.strip("~"):
            assert client.patch("/settings", json={"export_folder": folder}).status_code == 422
    assert sorted(home.rglob("*")) == before


def test_damage_to_a_package_is_noticed(client, piece):
    made = client.post(f"/pieces/{piece['id']}/export", json={}).json()
    assert client.get("/packages").json() == [{"folder": made["folder"], "damaged": []}]
    (Path(made["folder"]) / "text.txt").write_text("x")
    assert client.get("/packages").json()[0]["damaged"] == ["text.txt"]


def test_the_preview_shows_the_text_and_runs_nothing(client):
    piece = client.post("/pieces", json={"title": "<script>alert(1)</script>", "text": "नमः <img src=x onerror=alert(1)>"}).json()
    html = client.get(f"/pieces/{piece['id']}/preview").json()["html"]
    assert "नमः &lt;img" in html and "<script" not in html and "<img" not in html and "://" not in html


# ------------------------------------------------------------------ settings

def test_settings_are_kept_and_repaired(client, private_folder):
    assert client.get("/settings").json()["settings"]["language"] == "hi"
    assert client.patch("/settings", json={"language": "en", "text_size": 140}).json()["settings"]["text_size"] == 140
    path = private_folder / "settings.json"
    assert path.stat().st_mode & 0o777 == 0o600
    path.write_text('{"language": "klingon", "text_size": 120, "unknown": 1}')
    found = client.get("/settings").json()
    assert (found["settings"]["language"], found["settings"]["text_size"], found["folder"]) == ("hi", 120, str(private_folder))
    path.write_text("not json")
    assert client.get("/settings").json()["settings"]["text_size"] == 100


def test_a_full_disk_is_said_plainly(client, piece, monkeypatch):
    from sanstok.writing import files

    def full(*_, **__):
        raise OSError(28, "No space left on device", "secret-name")
    monkeypatch.setattr(files, "write_new", full)
    reply = client.put(f"/pieces/{piece['id']}", json=piece | {"text": "नवम्"})
    assert reply.status_code == 507 and said(reply)["code"] == "storage.failed" and "secret" not in reply.text

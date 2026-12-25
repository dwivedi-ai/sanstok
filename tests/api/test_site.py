"""The built pages are handed out beside the API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from sanstok.api import create_app, site

HERE = "http://127.0.0.1:8108"


@pytest.fixture
def pages(tmp_path):
    folder = tmp_path / "site"
    (folder / "assets").mkdir(parents=True)
    (folder / "index.html").write_text("<title>pages</title>", encoding="utf-8")
    (folder / "assets" / "a-1.js").write_text("1", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    return folder


@pytest.fixture
def client(pages, monkeypatch):
    app = create_app(warm=False)
    app.router.default.folder = pages
    return TestClient(app, base_url=HERE, follow_redirects=False)


@pytest.mark.parametrize("path", ["/", "/learn/B01", "/dictionary/gam.v1", "/write"])
def test_every_page_gets_the_frontend(client, path):
    answer = client.get(path)
    assert answer.status_code == 200 and "pages" in answer.text
    assert answer.headers["cache-control"] == "no-cache"
    assert "default-src 'self'" in answer.headers["content-security-policy"]


def test_files_with_changing_names_are_kept_by_the_browser(client):
    assert "immutable" in client.get("/assets/a-1.js").headers["cache-control"]
    assert client.get("/assets/old-2.js").status_code == 404


@pytest.mark.parametrize("path", ["/../secret.txt", "/%2e%2e/secret.txt", "/assets/%2e%2e/%2e%2e/secret.txt", "/..%2fsecret.txt", "//etc/passwd", "/%00"])
def test_nothing_outside_the_folder_is_given(client, path):
    answer = client.get(path)
    assert "secret" not in answer.text and "root:" not in answer.text


def test_the_api_keeps_its_own_answers(client):
    for answer in (client.get("/api/v1/nothing"), client.post("/api/v1/nothing", json={}), client.get("/api")):
        assert answer.status_code == 404 and answer.json()["error"]["code"] == "route.not_found"
    assert client.post("/learn", json={}).status_code == 404
    assert client.get("/", headers={"origin": "https://example.org"}).status_code == 403
    assert client.get("/", headers={"host": "example.org"}).status_code == 403


def test_says_what_to_do_when_the_pages_are_not_built(client, tmp_path):
    client.app.router.default.folder = tmp_path / "nothing"
    answer = client.get("/")
    assert answer.status_code == 503 and "sanstok setup --only pages" in answer.text
    assert site.FOLDER.name == "site"

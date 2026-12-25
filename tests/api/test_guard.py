"""Another web page open in the same browser must neither read nor change anything here."""

import logging

import pytest

from .conftest import FRONTEND, HERE, said

SECRET = "रहस्यम्"


@pytest.mark.parametrize("host", ["evil.example", "evil.example:8108", "127.0.0.1.evil.example", "localhost.evil.example:8108", "127.0.0.1@evil.example",
                                  "192.168.1.5:8108", "0.0.0.0:8108", "", "127.0.0.1:8108 evil", "2130706433", "[::2]:8108"])
def test_only_names_of_this_computer(client, host):
    reply = client.get("/settings", headers={"host": host})
    assert reply.status_code == 403 and said(reply)["code"] == "host.not_local"


@pytest.mark.parametrize("host", ["127.0.0.1", "127.0.0.1:8108", "localhost:9000", "LOCALHOST:8108", "[::1]:8108"])
def test_this_computer_is_let_in(client, host):
    assert client.get("/settings", headers={"host": host}).status_code == 200


@pytest.mark.parametrize("origin", ["https://evil.example", "null", "http://127.0.0.1:9999", "http://localhost:8108.evil.example", "http://localhost:5174",
                                    "https://localhost:5173", "file://", "http://evil.example#http://127.0.0.1:8108", ""])
@pytest.mark.parametrize("method, url", [("GET", "/pieces"), ("POST", "/pieces"), ("DELETE", "/pieces/2026-12-24-x"), ("OPTIONS", "/pieces")])
def test_foreign_pages_are_refused(client, origin, method, url):
    reply = client.request(method, url, headers={"origin": origin})
    assert reply.status_code == 403 and said(reply)["code"] == "origin.not_allowed"
    assert "access-control-allow-origin" not in reply.headers


def test_a_foreign_page_changes_nothing(client, piece):
    for origin in ("https://evil.example", "null"):
        client.request("DELETE", f"/pieces/{piece['id']}", headers={"origin": origin})
        client.put(f"/pieces/{piece['id']}", json=piece | {"text": "x"}, headers={"origin": origin})
    assert client.get(f"/pieces/{piece['id']}").json() == piece


@pytest.mark.parametrize("site, status", [("cross-site", 403), ("same-site", 403), ("same-origin", 200), ("none", 200)])
def test_requests_without_origin_tell_where_they_come_from(client, site, status):
    """<img> and <script> of another page send no Origin, but the browser adds Sec-Fetch-Site."""
    assert client.get("/pieces", headers={"sec-fetch-site": site}).status_code == status


def test_the_frontend_and_our_own_page_may_read(client):
    for origin in (FRONTEND, HERE):
        reply = client.get("/settings", headers={"origin": origin, "sec-fetch-site": "cross-site"})
        assert reply.status_code == 200 and reply.headers["access-control-allow-origin"] == origin and "Origin" in reply.headers["vary"]
    asked = client.request("OPTIONS", "/pieces/x", headers={"origin": FRONTEND, "access-control-request-method": "PUT"})
    assert asked.status_code == 204 and "PUT" in asked.headers["access-control-allow-methods"] and asked.headers["access-control-allow-origin"] == FRONTEND


def test_errors_reach_the_frontend_too(client):
    reply = client.get("/pieces/2020-01-01-none", headers={"origin": FRONTEND})
    assert reply.status_code == 404 and reply.headers["access-control-allow-origin"] == FRONTEND


@pytest.mark.parametrize("kind", ["text/plain", "application/x-www-form-urlencoded", "multipart/form-data; boundary=x", ""])
def test_a_plain_form_is_not_json(client, kind):
    reply = client.post("/pieces", content=b'{"title": "x"}', headers={"content-type": kind})
    assert reply.status_code == 415 and said(reply)["code"] == "request.not_json"
    assert client.get("/pieces").json() == []


def test_too_large(client, piece):
    huge = client.put(f"/pieces/{piece['id']}", json=piece | {"text": "क" * 1_500_000})
    assert huge.status_code == 413 and said(huge)["code"] == "request.too_large"

    def chunks():                                  # without a Content-Length
        for _ in range(80):
            yield b" " * 65_536
    assert client.post("/pieces", content=chunks(), headers={"content-type": "application/json"}).status_code == 413
    assert client.get(f"/pieces/{piece['id']}").json() == piece


def test_nothing_is_kept_by_the_browser(client):
    headers = client.get("/settings").headers
    assert headers["cache-control"] == "no-store" and headers["x-content-type-options"] == "nosniff"


def test_only_a_local_frontend_can_be_named():
    from sanstok.api.guard import local_origin
    assert local_origin("http://LocalHost:5173/") == "http://localhost:5173"
    for bad in ("https://evil.example", "http://127.0.0.1.evil.example", "http://localhost:5173/page", "*", "null", "", "http://user@localhost:1", "http://localhost:99999"):
        with pytest.raises(ValueError):
            local_origin(bad)


def test_what_the_person_wrote_is_in_no_log_and_no_error(client, caplog, monkeypatch):
    from sanstok.api.parts import part

    def breaks(*_, **__):
        raise RuntimeError(f"cannot read {SECRET}")
    caplog.set_level(logging.DEBUG)
    for name, broken in (("writing", "create"), ("writing", "list_pieces")):
        module = __import__(f"sanstok.{name}", fromlist=[name])
        monkeypatch.setattr(module, broken, breaks)
        assert part(name).__getattr__(broken) is breaks
    replies = [client.post("/pieces", json={"title": SECRET}), client.get("/pieces", params={"q": SECRET})]
    replies += [client.post("/pieces", json={SECRET: "x"}), client.post("/pieces", json={"kind": SECRET}), client.get(f"/pieces/{SECRET}"),
                client.post("/pieces", content=f'{{"title": "{SECRET}'.encode(), headers={"content-type": "application/json"}),
                client.post("/placement/suggest", json={"results": {SECRET: "perhaps"}}), client.post("/pieces", json={"title": SECRET * 100})]
    assert [r.status_code for r in replies] == [500, 500, 422, 422, 404, 400, 422, 422]
    for reply in replies:
        said(reply)
        assert SECRET not in reply.text and "\\u0930\\u0939" not in reply.text
    assert "RuntimeError at" in caplog.text        # the place and kind are noted
    noted = " ".join(r.getMessage() for r in caplog.records if r.name.startswith("sanstok"))
    assert SECRET not in noted and "Traceback" not in noted


def test_no_pages_that_load_from_elsewhere(client):
    """FastAPI's own documentation pages fetch scripts from the internet."""
    for page in ("docs", "redoc"):
        answer = client.get(f"http://127.0.0.1:8108/{page}").text.lower()
        assert not any(word in answer for word in ("swagger", "redoc", "//cdn", "https://"))

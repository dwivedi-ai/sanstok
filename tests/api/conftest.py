"""The API is tested as a client sees it. Every test writes in a folder of its own, never in the person's real one.

Tests that ask about language need the built data and are skipped without it.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sanstok import paths
from sanstok.api import create_app

HERE = "http://127.0.0.1:8108"
FRONTEND = "http://localhost:5173"
DATA = ("dictionary.db", "corpus.db", "reader.msgpack", "vidyut/kosha/padas.fst")
WRONG, MENDED, RIGHT = "अहं गच्छति।", "अहं गच्छामि।", "बालकः गच्छति।"


def has_data() -> bool:
    return all((paths.data_dir() / name).exists() for name in DATA)


needs_data = pytest.mark.skipif(not has_data(), reason="the language data is not built")


@pytest.fixture(autouse=True)
def private_folder(tmp_path, monkeypatch) -> Path:
    folder = tmp_path / "Sanstok"
    monkeypatch.setenv("SANSTOK_USER", str(folder))
    assert paths.user_dir() == folder
    return folder


class Client(TestClient):
    """Paths begin after /api/v1."""

    def request(self, method, url, **more):
        return super().request(method, f"/api/v1{url}" if str(url).startswith("/") and not str(url).startswith("/api") else url, **more)


@pytest.fixture
def client(private_folder):
    with Client(create_app([FRONTEND], warm=False), base_url=HERE) as found:
        yield found


@pytest.fixture
def piece(client) -> dict:
    return client.post("/pieces", json={"title": "मम ग्रामः", "text": "मम ग्रामः सुन्दरः अस्ति।"}).json()


def said(reply) -> dict:
    """The error of a reply, after checking that it speaks both languages."""
    error = reply.json()["error"]
    assert error["message"]["hi"].strip() and error["message"]["en"].strip()
    assert any("\u0900" <= c <= "\u097f" for c in error["message"]["hi"])
    return error

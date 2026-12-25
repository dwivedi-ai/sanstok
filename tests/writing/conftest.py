from __future__ import annotations

from pathlib import Path

import pytest

from sanstok import paths


@pytest.fixture(autouse=True)
def private_folder(tmp_path, monkeypatch) -> Path:
    """Every test writes in its own folder, never in the person's real one."""
    folder = tmp_path / "Sanstok"
    monkeypatch.setenv("SANSTOK_USER", str(folder))
    assert paths.user_dir() == folder
    return folder


@pytest.fixture
def pieces(private_folder) -> Path:
    return private_folder / "pieces"


class Clock:
    def __init__(self, monkeypatch):
        from datetime import datetime, timedelta, timezone

        from sanstok.writing import store
        self.now = datetime(2026, 12, 24, 10, 0, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        monkeypatch.setattr(store, "now", lambda: self.now)

    def forward(self, **time) -> None:
        from datetime import timedelta
        self.now += timedelta(**time)


@pytest.fixture
def clock(monkeypatch) -> Clock:
    return Clock(monkeypatch)

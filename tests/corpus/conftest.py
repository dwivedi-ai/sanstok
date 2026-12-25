from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from sanstok.corpus import make
from sanstok.paths import data_dir

SMALL = Path(__file__).parent / "fixture" / "dcs_small.zip"


@pytest.fixture(scope="session")
def small_data(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A data folder whose corpus.db is built from six real chapters."""
    folder = tmp_path_factory.mktemp("data")
    with zipfile.ZipFile(SMALL) as archive:
        make.write(archive, folder / "corpus.db")
    return folder


@pytest.fixture
def small(small_data: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SANSTOK_DATA", str(small_data))
    return small_data


@pytest.fixture
def full() -> None:
    if not (data_dir() / "corpus.db").exists():
        pytest.skip("data/corpus.db is not built")

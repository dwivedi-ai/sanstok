"""These tests read the built dictionary. Without data/dictionary.db they are skipped."""

import sqlite3

import pytest

from sanstok import paths


def pytest_collection_modifyitems(items):
    if (paths.data_dir() / "dictionary.db").exists():
        return
    skip = pytest.mark.skip(reason="data/dictionary.db is not built")
    for item in items:
        if "/tests/dictionary/" in str(item.path) and item.path.name != "test_units.py":
            item.add_marker(skip)


@pytest.fixture(scope="module")
def db():
    con = sqlite3.connect(f"file:{paths.data_dir() / 'dictionary.db'}?mode=ro", uri=True)
    yield con
    con.close()

import pytest

from sanstok.paths import MissingData, need


@pytest.fixture(scope="session")
def built():
    """Skip where the data has not been built."""
    try:
        need("reader.msgpack")
        need("corpus.db")
        need("dictionary.db")
    except MissingData as missing:
        pytest.skip(str(missing))

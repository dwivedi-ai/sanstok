import pytest


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    """No test may touch what a real learner has written."""
    monkeypatch.setenv("SANSTOK_USER", str(tmp_path / "learner"))
    return tmp_path / "learner"

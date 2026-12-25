"""YAML keeps only the last of two equal keys in one entry and says nothing: an answer or a meaning would be lost unseen."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

CONTENT = Path(__file__).parents[2] / "content"
FILES = sorted(CONTENT.rglob("*.yaml"))
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def repeated(node: yaml.Node | None) -> list[str]:
    found, waiting = [], [node] if node else []
    while waiting:
        one = waiting.pop()
        if isinstance(one, yaml.MappingNode):
            keys = [key.value for key, _ in one.value if isinstance(key, yaml.ScalarNode)]
            found += [f"line {one.start_mark.line + 1}: {k}" for k in set(keys) if keys.count(k) > 1]
            waiting += [value for _, value in one.value]
        elif isinstance(one, yaml.SequenceNode):
            waiting += one.value
    return found


def test_it_finds_one():
    assert repeated(yaml.compose("- a: 1\n  b: 2\n  a: 3\n")) == ["line 1: a"]


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(CONTENT)))
def test_no_key_twice(path: Path):
    assert repeated(yaml.compose(path.read_text(encoding="utf-8"), Loader=Loader)) == []

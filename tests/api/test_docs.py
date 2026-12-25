"""README.md and the API guide keep up with the program."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from sanstok import cli, learn, paths
from sanstok.api import credits

from .examples import GUIDE, marker
from .test_routes import operations

README = Path(__file__).resolve().parents[2] / "README.md"


def test_the_guide_shows_every_route(client):
    text = GUIDE.read_text(encoding="utf-8")
    for name, (method, path) in operations(client).items():
        begin, end = marker(name)
        assert text.count(begin) == 1, f"{method} {path} is not in the guide: add {begin} {end} and run tests/api/examples.py"
        example = text[text.index(begin):]
        assert f"```http\n{method} /api/v1" in example[:example.index(end)], f"{name} has no example yet: run tests/api/examples.py"
    assert "/tmp/" not in text and "slp1" in text


def test_every_error_code_is_in_the_guide():
    source = Path(credits.__file__).parent
    code = "".join(p.read_text(encoding="utf-8") for p in source.rglob("*.py"))
    codes = set(re.findall(r'"((?:request|host|origin|route|part|data|piece|storage|pdf|alone|sample|card|export|licence|table|compose)\.[a-z_]+)"', code))
    codes |= {f"{what}.not_found" for what in re.findall(r'not_found\("(\w+)"', code)}
    text = GUIDE.read_text(encoding="utf-8")
    assert len(codes) > 25 and [c for c in sorted(codes) if f"`{c}`" not in text] == []


def test_the_guide_names_every_part_a_step_of_a_lesson_holds():
    text = GUIDE.read_text(encoding="utf-8")
    rows = dict(re.findall(r"^\| `(\w+)` \| (.+) \|$", text[text.index("`kind` says which part is filled"):].split("**Options**")[0], re.M))
    held: dict[str, set[str]] = {}
    for step in (step for lesson in learn.lessons() for step in lesson.steps):
        held.setdefault(step.kind, set()).update(name for name, value in step if value is not None and name != "kind")
    rows.pop("kind")                               # the head of the table
    assert held and set(held) == set(rows)
    assert {kind: names for kind, names in held.items() if any(f"`{name}`" not in rows[kind] for name in names)} == {}


def test_every_work_is_credited():
    """When this fails, a source was added: run `uv run sanstok credits --write README.md`."""
    text = README.read_text(encoding="utf-8")
    block = text[text.index(credits.BEGIN):text.index(credits.END)]
    assert block == f"{credits.BEGIN}\n{credits.as_markdown()}\n"
    named = [str(about["label"]) for path in (paths.content_dir() / "sources").glob("*.yaml") for about in yaml.safe_load(path.read_text(encoding="utf-8")).values()]
    addresses = {c.url for c in credits.sources() if c.url}
    assert len(named) == len(credits.sources()) > 50 and all(a.rstrip("/") in block for a in addresses)


def test_credits_are_written_between_their_marks(tmp_path, capsys):
    readme = tmp_path / "README.md"
    readme.write_text(f"before\n{credits.BEGIN}\nold\n{credits.END}\nafter\n", encoding="utf-8")
    assert cli.main(["credits", "--write", str(readme)]) == 0
    text = readme.read_text(encoding="utf-8")
    assert text.startswith("before\n") and text.endswith("\nafter\n") and "Vaidya" in text and "\nold\n" not in text
    assert credits.write_into(readme) is False
    assert "GPL" in text and "CC BY-SA 4.0" in text


def test_the_readme_names_the_commands_that_exist():
    text = README.read_text(encoding="utf-8")
    commands = set(cli._parser()._subparsers._group_actions[0].choices)
    assert {c for c in commands if f"sanstok {c}" not in text} == set()
    assert not {m for m in re.findall(r"sanstok (\w+)", text) if m.islower() and m in ("install", "start", "run")}

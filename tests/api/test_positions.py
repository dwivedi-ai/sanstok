"""Positions are Unicode code points. JavaScript counts UTF-16 units: the snippet of the guide converts, and is run here."""

from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from .conftest import RIGHT, needs_data
from .examples import GUIDE

TEXTS = ["", "abc", "रामः वनं गच्छति।", "😀 रामः 😀 गच्छति", "𑀭𑀸𑀫𑀂 🙏🏽", "क्षत्रियः\n👨‍👩‍👧 ॥"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_the_javascript_of_the_guide():
    code = re.search(r"```js\n(.*?)```", GUIDE.read_text(encoding="utf-8"), re.DOTALL)[1]
    code += "\nconst out = JSON.parse(process.argv[1]).map(t => { const p = positions(t), n = [...t].length;" \
            "\n  return [...Array(n + 1).keys()].map(i => [p.toJs(i), p.fromJs(p.toJs(i))]); });\nconsole.log(JSON.stringify(out));"
    done = subprocess.run(["node", "-e", code, json.dumps(TEXTS)], capture_output=True, text=True, timeout=30, check=True)
    for text, found in zip(TEXTS, json.loads(done.stdout), strict=True):
        wanted = [[len(text[:i].encode("utf-16-le")) // 2, i] for i in range(len(text) + 1)]
        assert found == wanted


@needs_data
def test_positions_after_an_emoji_are_code_points(client):
    text = f"😀😀 {RIGHT}"
    words = client.post("/read/words", json={"text": text}).json()["sentences"]
    found = [(w["surface"], text[w["start"]:w["end"]]) for s in words for w in s["readings"][0]["words"]]
    assert ("गच्छति", "गच्छति") in found and all(surface == cut for surface, cut in found)
    added = client.post("/compose/insert", json={"text": text, "cursor": len(text) - len("गच्छति।"), "entry_id": "vana.n",
                                                 "features": {"pos": "n", "gender": "n", "case": 2, "number": 1}}).json()
    assert added["result"] in (f"😀😀 बालकः {v} गच्छति।" for v in ("वनं", "वनम्"))

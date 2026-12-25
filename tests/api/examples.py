"""One real call of every route, in an order that works. The tests run them, and `docs/API guide.md` shows them.

Rewrite the examples in the guide (in a folder of its own, never the person's):  uv run --no-sync python tests/api/examples.py
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

GUIDE = Path(__file__).resolve().parents[2] / "docs" / "API guide.md"
Known = dict[str, Any]                             # what earlier answers gave: ids, versions


@dataclass(frozen=True)
class Call:
    name: str                                      # operationId: the name of the route
    method: str
    url: str                                       # {piece} stands for something learnt from an earlier call
    body: Any = None                               # or a function of what is known
    learn: Callable[[Any], Known] | None = None
    needs_data: bool = True


def _piece(known: Known) -> dict:
    return known["piece_now"] | {"text": "मम ग्रामः सुन्दरः अस्ति। तत्र नदी वहति।", "purpose": "मेरे गाँव के बारे में"}


TEXT = "बालकः विद्यालयं गच्छति। अहं गच्छति।"
GACCHATI = {"pos": "v", "lakara": "lat", "person": 3, "number": 1, "voice": "active", "pada": "P"}

CALLS: tuple[Call, ...] = (
    Call("health", "GET", "/health", needs_data=False),
    Call("get_settings", "GET", "/settings", needs_data=False),
    Call("change_settings", "PATCH", "/settings", {"language": "hi", "latin": True, "author": "लेखकः", "started": True}, needs_data=False),
    Call("home", "GET", "/home"),
    # the first check
    Call("get_placement", "GET", "/placement"),
    Call("grade_placement", "POST", "/placement/grade", {"item_id": "P-1", "answer": "बालकः विद्यालयं गच्छति"}),
    Call("suggest_start", "POST", "/placement/suggest", {"results": {"P-1": True, "P-2": False}, "level": None}),
    Call("begin_at", "POST", "/placement/begin", {"lesson": "A01"}),
    # words
    Call("find_word", "GET", "/words/find?q=नास्ति"),
    Call("open_word", "GET", "/words/gam.v1"),
    Call("word_family", "GET", "/words/gam.v1/family?upto=5"),
    Call("word_table", "GET", "/words/deva.n/tables/m?case=1&case=2&number=1&number=3"),
    Call("explain_form", "POST", "/words/gam.v1/explain", {"features": GACCHATI, "text": "gacCati"}),
    Call("word_frames", "GET", "/words/gam.v1/frames?voice=active"),
    Call("word_examples", "GET", "/words/gam.v1/examples?limit=2"),
    Call("save_word", "PUT", "/words/gam.v1/practice"),
    Call("list_known_words", "GET", "/progress/words"),
    Call("drop_word", "DELETE", "/words/gam.v1/practice"),
    Call("list_words", "GET", "/words?id=deva.n&id=mitra.n"),
    Call("find_lemma", "GET", "/words/by-lemma?q=mitra"),
    Call("describe_forms", "POST", "/words/describe", {"features": [{"pos": "n", "gender": "m", "case": 2, "number": 1}, GACCHATI]}),
    # dictionary
    Call("search_dictionary", "GET", "/dictionary/search?q=गच्छति&limit=2"),
    Call("browse_dictionary", "GET", "/dictionary/browse?level=1&topic=nature&limit=2"),
    Call("list_topics", "GET", "/dictionary/topics"),
    Call("get_entry", "GET", "/dictionary/deva.n"),
    # write
    Call("typed_readings", "GET", "/text/readings?q=namaste"),
    Call("check_text", "POST", "/check", {"text": TEXT}, lambda r: {"mark": next(iter(r["diagnostics"]), None)}),
    Call("record_mistake", "POST", "/mistakes", lambda known: {"diagnostic": known["mark"], "sentence": "अहं गच्छति।"}),
    Call("read_words", "POST", "/read/words", {"text": "रामो वनं गच्छति।"}),
    Call("read_text", "POST", "/read", {"text": "रामो वनं गच्छति।"}),
    Call("advise", "POST", "/compose/advice", {"text": "बालकः गच्छति।", "cursor": 6}),
    Call("insert_form", "POST", "/compose/insert", {"text": "बालकः गच्छति।", "cursor": 6, "entry_id": "grAma.n",
                                                     "features": {"pos": "n", "gender": "m", "case": 2, "number": 1}}),
    Call("list_changes", "POST", "/compose/changes", {"sentence": "बालकः फलं खादति।"}),
    Call("apply_change", "POST", "/compose/changes/apply", {"sentence": "बालकः फलं खादति।", "change_id": "past"}),
    Call("build_sentence", "POST", "/compose/build", {"spec": {"verb": "KAd.v1", "lakara": "lat", "parts": [
        {"role": "agent", "entry_id": "bAlaka.n"}, {"role": "object", "entry_id": "Pala.n", "number": 3}]}}),
    # learn and review
    Call("course_map", "GET", "/lessons?stage=A"),
    Call("get_lesson", "GET", "/lessons/A07"),
    Call("grade_exercise", "POST", "/exercises/grade", {"exercise_id": "A01-8", "answer": "sadA paThAmi", "lang": "hi", "help": 0}),
    Call("settle_exercise", "POST", "/exercises/settle", lambda known: {"exercise_id": "A01-7", "graded": UNSURE, "same": True}),
    Call("show_answer", "GET", "/exercises/answer?exercise_id=A01-8"),
    Call("complete_lesson", "POST", "/lessons/A01/complete"),
    Call("drill_topics", "GET", "/drills/topics"),
    Call("make_drill", "GET", "/drills?skill=case.2.s&n=2", learn=lambda r: {"drill": r[0]}),
    Call("review_today", "GET", "/review?n=1", learn=lambda r: {"card": r["cards"][0]} if r["cards"] else {}),
    Call("answer_card", "POST", "/review/{card}", lambda known: {"exercise_id": known["card"]["exercise"]["id"], "answer": answer_to(known["card"]["exercise"])}),
    Call("settle_card", "POST", "/review/{other_card}/settle", lambda known: {"exercise_id": known["other_card"]["exercise"]["id"], "graded": UNSURE, "same": False}),
    # library
    Call("list_passages", "GET", "/library/passages?level=1"),
    Call("get_passage", "GET", "/library/passages/{passage}"),
    Call("list_idioms", "GET", "/library/idioms?q=धैर्य"),
    Call("list_maxims", "GET", "/library/maxims?q=crow"),
    Call("list_sayings", "GET", "/library/sayings?misquoted=true"),
    Call("list_patterns", "GET", "/library/patterns?level=1"),
    Call("list_rules", "GET", "/library/rules?level=1"),
    Call("get_rule", "GET", "/library/rules/2.3.12"),
    Call("list_figures", "GET", "/library/figures"),
    Call("list_faults", "GET", "/library/faults"),
    Call("revising_steps", "GET", "/library/checklist?kind=letter"),
    Call("list_tags", "GET", "/library/tags"),
    Call("list_false_friends", "GET", "/library/false-friends?word=अनुवाद"),
    # writing
    Call("list_templates", "GET", "/templates"),
    Call("get_template", "GET", "/templates/letter"),
    Call("create_piece", "POST", "/pieces", {"kind": "essay", "title": "मम ग्रामः", "text": "मम ग्रामः सुन्दरः अस्ति।"},
         lambda r: {"piece": r["id"], "piece_now": r}),
    Call("save_piece", "PUT", "/pieces/{piece}", _piece, lambda r: {"piece_now": r}),
    Call("get_piece", "GET", "/pieces/{piece}"),
    Call("list_pieces", "GET", "/pieces?q=ग्रामः&status=draft&sort=updated"),
    Call("list_versions", "GET", "/pieces/{piece}/versions"),
    Call("get_version", "GET", "/pieces/{piece}/versions/1"),
    Call("restore_version", "POST", "/pieces/{piece}/versions/1/restore"),
    Call("piece_readiness", "GET", "/pieces/{piece}/readiness"),
    Call("list_licences", "GET", "/licences"),
    Call("preview_piece", "GET", "/pieces/{piece}/preview"),
    Call("finish_piece", "POST", "/pieces/{piece}/finish", {"licence": "CC BY-SA 4.0"}),
    Call("export_piece", "POST", "/pieces/{piece}/export", {"folder": ""}),
    Call("check_packages", "GET", "/packages"),
    Call("delete_piece", "DELETE", "/pieces/{piece}"),
    Call("list_trash", "GET", "/trash"),
    Call("restore_deleted", "POST", "/trash/{piece}/restore"),
    # alone
    Call("start_sample", "POST", "/samples", {"title": "अद्य", "minutes": 15}, lambda r: {"sample": r["piece"]["id"]}),
    Call("running_sample", "GET", "/samples/running"),
    Call("end_sample", "POST", "/samples/{sample}/end", {"text": "अद्य अहं गृहं गच्छामि। तत्र माता अस्ति।"}),
    Call("list_samples", "GET", "/samples"),
    Call("get_progress", "GET", "/progress"),
    Call("list_sources", "GET", "/sources?id=vaidya"),
)

UNSURE = {"correct": False, "close": False, "verdict": "unsure", "message": {"hi": "हमारा उत्तर: आज मैं नहीं जाता", "en": "Our answer: Today I do not go"}, "expected": [],
          "diagnostics": [{"code": "answer.unlisted", "level": "check", "start": 0, "end": 0, "title": {"hi": "हम तय नहीं कर सके", "en": "We cannot tell"},
                           "hints": [], "explain": {"hi": "हम तय नहीं कर सके", "en": "We cannot tell"}, "rules": [], "confidence": 0.5}]}


def answer_to(shown: dict) -> Any:
    """The right answer, as a client would send it. The API does not give it away, so it is looked up in the lessons."""
    from sanstok import learn
    exercise = learn.find(shown["id"]) or next(i.exercise for i in learn.placement().items if i.exercise.id == shown["id"])
    if exercise.kind == "match":
        return list(range(len(exercise.options)))
    if exercise.kind == "from_sanskrit":
        return next(a[3:] for a in exercise.answers if a.startswith("hi:"))
    return exercise.answers[0].replace("_", " ")


def play(client: Any, calls: tuple[Call, ...] = CALLS) -> Iterator[tuple[Call, str, Any, Any]]:
    """Make every call in turn: (call, address, body, reply)."""
    known: Known = {}
    for call in calls:
        if call.name == "review_today":
            _make_due(client, known)
        if call.name == "get_passage":
            known["passage"] = client.get("/library/passages?level=1").json()[0]["id"]
        url = re.sub(r"\{(\w+)\}", lambda m: known[m[1]]["id"] if isinstance(known[m[1]], dict) else known[m[1]], call.url)
        body = call.body(known) if callable(call.body) else call.body
        reply = client.request(call.method, url, json=body) if body is not None else client.request(call.method, url)
        if call.learn and reply.status_code < 300:
            known.update(call.learn(reply.json()))
        yield call, url, body, reply


def _make_due(client: Any, known: Known) -> None:
    """Cards come back tomorrow at the earliest: move the whole learning journal two days into the past."""
    from datetime import datetime, timedelta

    from sanstok.paths import user_dir
    for path in (user_dir() / "learning").glob("journal-*.jsonl"):
        lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        for event in lines:
            event["at"] = (datetime.fromisoformat(event["at"]) - timedelta(days=2)).isoformat(timespec="seconds")
        path.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n" for event in lines), encoding="utf-8")
    cards = client.get("/review?n=3").json()["cards"]
    known["other_card"] = cards[-1]


# ------------------------------------------------------------------ showing them in the guide

def shorten(value: Any, room: int = 3) -> Any:
    """Enough to see the shape: the first items of a list, the beginning of a long text, no features that do not apply."""
    if isinstance(value, dict):
        return {k: shorten({n: x for n, x in v.items() if x not in (None, "")} if k == "features" and isinstance(v, dict) else v, room) for k, v in value.items()}
    if isinstance(value, list):
        if len(value) <= 6 and not any(isinstance(v, (dict, list)) for v in value):
            return [shorten(v) for v in value]
        kept = [shorten(v, 1 if room > 1 else room) for v in value[:room]]
        return kept + [f"… {len(value) - room} more"] if len(value) > room else kept
    if isinstance(value, str) and len(value) > 100:
        return value[:90] + " …"
    return value


def _compact(value: Any, indent: int = 0, width: int = 170) -> str:
    """JSON in which short objects stay on one line."""
    flat = json.dumps(value, ensure_ascii=False)
    if len(flat) + indent <= width or not isinstance(value, (dict, list)) or not value:
        return flat
    pad = " " * (indent + 2)
    if isinstance(value, dict):
        inner = [f"{pad}{json.dumps(k)}: {_compact(v, indent + 2, width)}" for k, v in value.items()]
        return "{\n" + ",\n".join(inner) + "\n" + " " * indent + "}"
    return "[\n" + ",\n".join(pad + _compact(v, indent + 2, width) for v in value) + "\n" + " " * indent + "]"


def as_markdown(call: Call, url: str, body: Any, reply: Any, home: str) -> str:
    asked = f"{call.method} /api/v1{url}" + (f"\n{_compact(shorten(body))}" if body is not None else "")
    answer = _compact(shorten(reply.json(), 2)).replace(home, "/home/you/Sanstok")
    return f"```http\n{asked}\n```\n```json\n{answer}\n```"


def marker(name: str) -> tuple[str, str]:
    return f"<!-- example {name} -->", "<!-- end -->"


def write_guide(client: Any, guide: Path, home: str) -> list[str]:
    """Fill every example of the guide. Returns the names of routes the guide does not mention."""
    text, absent = guide.read_text(encoding="utf-8"), []
    for call, url, body, reply in play(client):
        assert reply.status_code < 300, (call.name, reply.status_code, reply.text[:300])
        begin, end = marker(call.name)
        block = f"{begin}\n{as_markdown(call, url, body, reply, home)}\n{end}"
        text, count = re.subn(re.escape(begin) + ".*?" + re.escape(end), lambda _: block, text, count=1, flags=re.DOTALL)
        absent += [] if count else [call.name]
    guide.write_text(text, encoding="utf-8")
    return absent


def main() -> int:
    with tempfile.TemporaryDirectory() as folder:
        os.environ["SANSTOK_USER"] = folder
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from api.conftest import FRONTEND, HERE, Client

        from sanstok.api import create_app
        with Client(create_app([FRONTEND], warm=False), base_url=HERE) as client:
            absent = write_guide(client, GUIDE, folder)
    if absent:
        sys.stderr.write(f"not in the guide: {', '.join(absent)}\n")
    return bool(absent)


if __name__ == "__main__":
    sys.exit(main())

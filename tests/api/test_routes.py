"""Every route once, with a real call; both languages everywhere; bad input."""

from __future__ import annotations

import re

import pytest

from .conftest import needs_data, said
from .examples import CALLS, play

# Quotations from old texts have no translation: the corpus and Vaidya's dictionary give none.
UNTRANSLATED = re.compile(r"\.examples\.\d+\.meaning$")


def operations(client) -> dict[str, tuple[str, str]]:
    paths = client.get("/openapi.json").json()["paths"]
    return {op["operationId"]: (method.upper(), path) for path, methods in paths.items() for method, op in methods.items()}


def one_sided(value, where: str = "") -> list[str]:
    """Places where a text for the reader lacks a language."""
    if isinstance(value, dict):
        if set(value) == {"hi", "en"} and all(isinstance(v, str) for v in value.values()):
            return [] if (value["hi"].strip() and value["en"].strip()) or UNTRANSLATED.search(where) else [where]
        return [p for k, v in value.items() for p in one_sided(v, f"{where}.{k}")]
    if isinstance(value, list):
        return [p for i, v in enumerate(value) for p in one_sided(v, f"{where}.{i}")]
    return []


def test_the_list_of_examples_is_complete(client):
    assert sorted(c.name for c in CALLS) == sorted(operations(client))


def test_every_route_has_a_name_and_says_what_it_does(client):
    paths = client.get("/openapi.json").json()["paths"]
    for path, methods in paths.items():
        for method, op in methods.items():
            assert op["tags"] and op["summary"] and re.fullmatch(r"[a-z_]+", op["operationId"])
            assert op.get("description") or op["operationId"] == "get_template", (method, path)


@needs_data
def test_every_route_answers_in_both_languages(client):
    asked, addresses = [], operations(client)
    for call, url, body, reply in play(client):
        assert reply.status_code in (200, 201), (call.name, reply.status_code, reply.text[:400])
        assert one_sided(reply.json()) == [], call.name
        method, template = addresses[call.name]
        pattern = re.sub(r"\\\{\w+\\\}", "[^/]+", re.escape(template))
        assert method == call.method and re.fullmatch(pattern, "/api/v1" + url.partition("?")[0]), (call.name, url)
        asked.append(call.name)
    assert len(asked) == len(CALLS)


BAD = [
    ("GET", "/words/gam v1", None), ("GET", "/words/" + "a" * 200, None), ("GET", "/words", None), ("GET", "/words/gam.v1/family?upto=9", None),
    ("GET", "/words/deva.n/tables/m?case=9", None), ("GET", "/words/find", None), ("GET", "/words/find?q=" + "क" * 400, None),
    ("POST", "/words/gam.v1/explain", {}), ("POST", "/words/gam.v1/explain", {"features": {"pos": "zz"}}), ("GET", "/words/gam.v1/examples?limit=0", None),
    ("GET", "/dictionary/search", None), ("GET", "/dictionary/search?q=a&limit=5000", None), ("GET", "/dictionary/search?q=a&lang=fr", None),
    ("GET", "/dictionary/browse?offset=-1", None), ("GET", "/dictionary/browse?level=0", None),
    ("POST", "/check", {}), ("POST", "/check", {"text": 5}), ("POST", "/check", {"text": "क" * 20_001}), ("POST", "/check", {"text": "x", "style": "loud"}),
    ("POST", "/check", {"text": "x", "level": 9}), ("POST", "/check", ["x"]), ("POST", "/check", None), ("POST", "/check", {"text": "x", "more": 1}),
    ("POST", "/read", {"text": "x", "script": "greek"}), ("POST", "/compose/advice", {"text": "रामः", "cursor": -1}),
    ("POST", "/compose/advice", {"text": "रामः", "cursor": 5}), ("POST", "/compose/insert", {"text": "रामः", "cursor": 99, "entry_id": "deva.n", "features": {"pos": "n"}}),
    ("POST", "/compose/changes", {"sentence": "क" * 2001}), ("POST", "/compose/build", {"spec": {"verb": "gam.v1", "lakara": "never"}}),
    ("POST", "/mistakes", {"diagnostic": {"code": "x"}, "sentence": "x"}), ("GET", "/text/readings", None),
    ("GET", "/lessons?stage=Z", None), ("POST", "/exercises/grade", {"exercise_id": "A01-8"}), ("POST", "/exercises/grade", {"exercise_id": "A01-8", "answer": {"a": 1}}),
    ("GET", "/drills", None), ("GET", "/drills?skill=x&n=0", None), ("POST", "/placement/suggest", {"results": {}, "level": 10}), ("GET", "/review?n=0", None),
    ("GET", "/library/checklist?kind=poem", None), ("GET", "/library/rules?level=7", None),
    ("POST", "/pieces", {"kind": "poem"}), ("POST", "/pieces", {"kind": "sample"}), ("POST", "/pieces", {"title": "x" * 301}), ("POST", "/samples", {"minutes": 0}),
    ("GET", "/pieces?sort=size", None), ("PATCH", "/settings", {"text_size": 5}), ("PATCH", "/settings", {"language": "sa"}), ("PATCH", "/settings", {"colour": "red"}),
    ("GET", "/templates/poem", None),
]


@pytest.mark.parametrize("method, url, body", BAD, ids=[f"{m} {u[:40]} {i}" for i, (m, u, _) in enumerate(BAD)])
def test_bad_input_is_named_in_both_languages(client, method, url, body):
    reply = client.request(method, url, json=body) if body is not None else client.request(method, url)
    assert reply.status_code == 422, reply.text[:300]
    assert set(said(reply)) == {"code", "message", "fields"}


NOWHERE = [
    ("GET", "/nothing", "route"), ("GET", "/words/zzzz.n", "word"), ("GET", "/words/deva.n/tables/lat.P.active", "table"), ("GET", "/dictionary/zzzz.n", "word"),
    ("GET", "/lessons/Z99", "lesson"), ("POST", "/lessons/Z99/complete", "lesson"), ("GET", "/exercises/answer?exercise_id=nope", "exercise"),
    ("GET", "/library/rules/99.99.99", "rule"), ("GET", "/library/passages/nope", "passage"), ("GET", "/pieces/2020-01-01-nope", "piece"),
    ("DELETE", "/pieces/2020-01-01-nope", "piece"), ("GET", "/pieces/2020-01-01-nope/versions", "piece"), ("POST", "/trash/2020-01-01-nope/restore", "piece"),
    ("GET", "/templates/sample", "template"), ("GET", "/drills?skill=no.such.skill", "skill"), ("PUT", "/words/zzzz.n/practice", "word"),
]


@needs_data
@pytest.mark.parametrize("method, url, what", NOWHERE, ids=[f"{m} {u}" for m, u, _ in NOWHERE])
def test_what_is_not_there(client, method, url, what):
    reply = client.request(method, url)
    assert reply.status_code == 404 and said(reply)["code"] == f"{what}.not_found"


def test_broken_requests(client):
    kind = {"content-type": "application/json"}
    for content in (b"{", b"", b'{"text": "\xff\xfe"}', b"[" * 100_000):
        reply = client.post("/check", content=content, headers=kind)
        assert reply.status_code in (400, 422), content[:20]
        said(reply)
    half = client.post("/check", content=b'{"text": "\\ud83d"}', headers=kind)      # half of an emoji
    assert half.status_code == 422 and said(half)["fields"] == ["text"]
    assert said(client.request("PATCH", "/health"))["code"] == "route.method"


@needs_data
def test_answers_that_do_not_fit_the_exercise(client):
    for answer in ([99], "99", [-1], ["x"], [], "", "\n", [9, 9, 9, 9, 9, 9, 9]):
        for exercise in ("A01-1", "A01-2", "A01-6", "A01-7", "A01-8"):
            reply = client.post("/exercises/grade", json={"exercise_id": exercise, "answer": answer})
            assert reply.status_code in (200, 422), (exercise, answer, reply.text)
            if reply.status_code == 200:
                assert reply.json()["outcome"] in ("not_yet", "you_decide", "nearly")
                assert not reply.json()["graded"]["correct"], (exercise, answer)


@needs_data
def test_options_speak_the_language_of_the_reader(client):
    """In the lessons "जाता है · goes" is one string; a screen gets it apart, and never the answers."""
    shown = [s["exercise"] for x in client.get("/lessons?stage=A").json()["stages"][0]["lessons"] if x["state"] != "coming"
             for s in client.get(f"/lessons/{x['id']}").json()["steps"] if s["exercise"]]
    shown += [i["exercise"] for i in client.get("/placement").json()["items"]] + client.get("/drills?skill=word:gam.v1&n=10").json()
    kinds = {e["kind"] for e in shown}
    assert {"choose", "match", "order", "fill"} <= kinds and all(e["answers"] == [] for e in shown)
    for exercise in shown:
        for option in exercise["options"]:
            texts = [option["text"]["hi"], option["text"]["en"]] + ([option["left"]["hi"]] if option["left"] else [])
            assert all(texts) and not any(" · " in t or "|" in t for t in texts), exercise["id"]
            assert (option["left"] is not None) == (exercise["kind"] == "match")
    match = next(e for e in client.get("/lessons/A01").json()["steps"] if e["exercise"] and e["exercise"]["kind"] == "match")["exercise"]
    assert match["options"][0] == {"left": {"hi": "**पठामि**", "en": "**पठामि**"}, "text": {"hi": "पढ़ता/पढ़ती हूँ", "en": "I read"}}
    assert client.get(f"/exercises/answer?exercise_id={match['id']}").json()["pairs"] == match["options"]


@needs_data
def test_a_drill_from_before_a_restart_is_explained(client, monkeypatch):
    from sanstok.learn import drills
    old = client.get("/drills?skill=case.2.s&n=1").json()[0]["id"]
    monkeypatch.setattr(drills, "_made", type(drills._made)())          # as after a new start
    reply = client.post("/exercises/grade", json={"exercise_id": old, "answer": "x"})
    assert reply.status_code == 404 and "Open the list again" in said(reply)["message"]["en"]


@needs_data
def test_empty_and_strange_texts(client):
    for text in ("", " ", "\n\n", "।", "॥ १२ ॥", "😀 रामः 😀", "hello world", "\u200d", "a" * 300, "क्" * 50, "١٢٣", "רם", "\x00रामः"):
        for url in ("/read", "/read/words", "/check"):
            reply = client.post(url, json={"text": text})
            assert reply.status_code == 200, (url, text[:20], reply.text[:200])
        assert client.post("/compose/advice", json={"text": text, "cursor": len(text)}).status_code in (200, 422)
        assert client.post("/compose/changes", json={"sentence": text}).status_code == 200
        if text.strip("\x00"):
            assert client.get("/dictionary/search", params={"q": text[:200]}).status_code == 200
            assert client.get("/words/find", params={"q": text[:200]}).status_code == 200
            assert client.get("/text/readings", params={"q": text[:200]}).status_code == 200


@needs_data
def test_one_click(client):
    """The word panel opens small; tables come one by one; every named table exists; every shown form can be explained."""
    panel = client.get("/words/gam.v1").json()
    assert panel["family"]["tables"] == [] and panel["more"] and all(b["level"] <= 3 for b in panel["family"]["transformations"])
    shown = {b["id"]: b["sample"]["text"]["deva"] for b in panel["family"]["transformations"]}
    assert (shown["lat"], shown["lan"], shown["lrt"], shown["lot"], shown["tva"], shown["tum"]) == ("गच्छति", "अगच्छत्", "गमिष्यति", "गच्छतु", "गत्वा", "गन्तुम्")
    everything = client.get("/words/gam.v1/family?upto=5").json()["transformations"]
    assert len(everything) > len(shown) and "गमयति" in {b["sample"]["text"]["deva"] for b in everything}
    for button in panel["family"]["transformations"]:
        if button["table"]:
            table = client.get(f"/words/gam.v1/tables/{button['table']}")
            assert table.status_code == 200 and table.json()["id"] == button["table"]
        sample = button["sample"]
        made = client.post("/words/gam.v1/explain", json={"features": sample["features"], "text": sample["text"]["slp1"]})
        assert made.status_code in (200, 404), button["id"]
    unchanging = client.get("/words/na.ind").json()
    assert not unchanging["more"] and len(unchanging["family"]["transformations"]) == 1


@needs_data
def test_part_of_a_table(client):
    part = client.get("/words/deva.n/tables/m?case=1&case=2&number=1").json()
    assert [[c["forms"][0]["text"]["deva"] for c in row] for row in part["cells"]] in ([["देवः"], ["देवम्"]], [["देवः", "देवम्"]])
    assert len(part["rows"]) == len(part["cells"]) and len(part["columns"]) == len(part["cells"][0])
    assert client.get("/words/deva.n/tables/m?person=1").status_code == 422


@needs_data
def test_every_table_a_lesson_shows_can_be_fetched(client):
    shown = 0
    for stage in client.get("/lessons").json()["stages"]:
        for card in stage["lessons"]:
            if card["state"] == "coming":
                continue
            for step in client.get(f"/lessons/{card['id']}").json()["steps"]:
                if table := step["table"]:
                    only = [(k, v) for k, values in table.get("only", {}).items() for v in values]
                    reply = client.get(f"/words/{table['entry']}/tables/{table['table']}", params=only)
                    assert reply.status_code == 200, (card["id"], table, reply.text[:200])
                    assert all(c["features"][k] in v for row in reply.json()["cells"] for c in row for k, v in table.get("only", {}).items())
                    shown += 1
    assert shown > 10


@needs_data
def test_a_clicked_word_is_taken_apart(client):
    words = client.get("/words/find", params={"q": "नास्ति"}).json()["sentences"][0]["readings"][0]["words"]
    assert [w["text"]["deva"] for w in words] == ["न", "अस्ति"]
    assert [w["word"]["id"] for w in words] == ["na.ind", "as.v2"] and all(w["form"]["hi"] for w in words)


def test_a_missing_hindi_meaning_is_said():
    from sanstok.api.describing import brief
    from sanstok.contracts import Entry, Sense, Source, sa
    sense = Sense(id="x.n#1", en="a plant", source=Source(id="dcs"))
    one = brief(Entry(id="x.n", lemma=sa("x"), pos="n", senses=[sense]))
    assert one.hindi_missing and one.meaning.hi == one.meaning.en == "a plant" and not one.reviewed
    assert not brief(Entry(id="x.n", lemma=sa("x"), pos="n", senses=[sense.model_copy(update={"hi": "एक पौधा"})])).hindi_missing
    assert brief(Entry(id="x.n", lemma=sa("x"), pos="n", senses=[])).hindi_missing


@needs_data
def test_browsing_goes_on_without_gaps(client):
    first, second = (client.get(f"/dictionary/browse?level=1&limit=10&offset={o}").json() for o in (0, 10))
    whole = client.get("/dictionary/browse?level=1&limit=20").json()
    assert first["words"] + second["words"] == whole["words"] and first["more"]
    assert client.get("/dictionary/browse?level=1&topic=nature&offset=1000").json() == {"words": [], "more": False}


@needs_data
def test_words_stand_apart_until_the_learner_can_join_them(client):
    """बालिका गायन्ति looks like one girl. A beginner sees बालिकाः गायन्ति; the setting and the request can say otherwise."""
    def plural(**more):
        asked = {"sentence": "बालिका गायति।"} | more
        listed = {c["id"]: c["result"]["deva"] for c in client.post("/compose/changes", json=asked).json()}
        name = next(i for i, result in listed.items() if "गायन्ति" in result)
        assert client.post("/compose/changes/apply", json=asked | {"change_id": name}).json()["result"]["deva"] == listed[name]
        return listed[name].rstrip("। ")
    apart, joined = "बालिकाः गायन्ति", "बालिका गायन्ति"
    assert (plural(), plural(style="lasting"), plural(style="simple")) == (apart, joined, apart)
    assert client.patch("/settings", json={"style": "lasting"}).json()["settings"]["style"] == "lasting"
    assert (plural(), plural(style="simple")) == (joined, apart)
    assert client.patch("/settings", json={"style": None}).json()["settings"]["style"] is None and plural() == apart
    client.post("/lessons/D01/complete")
    assert plural() == apart
    client.post("/lessons/D02/complete")
    assert plural() == joined


@needs_data
def test_someone_placed_beyond_the_lessons_on_joining_can_join(client):
    from sanstok.api.learner import style_in_use
    client.post("/placement/begin", json={"lesson": "C01"})
    assert style_in_use() == "simple"
    client.post("/placement/begin", json={"lesson": "E01"})
    assert style_in_use() == "lasting"


@needs_data
def test_every_question_about_a_sentence_uses_the_same_style(client, monkeypatch):
    import sanstok.checker
    import sanstok.composer
    for url, body in (("/check", {"text": "रामः गच्छति।"}), ("/compose/changes", {"sentence": "रामः गच्छति।"})):
        client.post(url, json=body)                # opens the parts, which asks them a few things
    asked = []
    for module, names in ((sanstok.composer, ("advise", "insert_form", "changes", "apply_change", "build")), (sanstok.checker, ("check",))):
        for name in names:
            real = getattr(module, name)
            monkeypatch.setattr(module, name, lambda *args, real=real, name=name, **named: (asked.append((name, named.get("style") or args[-1])), real(*args, **named))[1])
    client.patch("/settings", json={"style": "traditional"})
    wanted = {"check_text", "advise", "insert_form", "list_changes", "apply_change", "build_sentence"}
    for call in CALLS:
        if call.name in wanted:
            body = {k: v for k, v in call.body.items() if k != "style"}
            assert client.request(call.method, call.url, json=body).status_code == 200
    assert len(asked) == 6 and {style for _, style in asked} == {"traditional"}


@needs_data
def test_a_sentence_that_cannot_be_built_says_why(client):
    for spec in ({"verb": "deva.n"}, {"verb": "zzzz.v1"}, {"verb": "gam.v1", "parts": [{"role": "agent", "entry_id": "zzzz.n"}]}):
        reply = client.post("/compose/build", json={"spec": spec})
        assert reply.status_code == 422 and said(reply)["code"] == "compose.cannot_build", spec


@needs_data
@pytest.mark.parametrize(("word", "entry"), [
    ("रचना", "racanA.n"), ("वर्षा", "varzA.n"),                                 # names of people today, but first of all ordinary nouns
    ("पितृ", "pitf.n"), ("गम्", "gam.v1"), ("दृश्", "dfS.v1"), ("प्रतीक्ष्", "prati-Ikz.v1"),      # as the dictionary has them
    ("मा", "mA.ind"), ("तम्", "tad.pron"), ("गच्छति", "gam.v1"), ("राजन्", "rAjan.n")])            # and these stay what they are in a sentence
def test_a_click_opens_the_word_that_is_meant(client, word, entry):
    [found] = client.get("/words/find", params={"q": word}).json()["sentences"][0]["readings"][0]["words"]
    assert found["word"]["id"] == entry and found["base"]["deva"] and found["form"]["hi"] and found["sure"]


@needs_data
@pytest.mark.parametrize(("typed", "among"), [("ramah", ["रामः"]), ("Aham gacchami.", ["अहम् गच्छामि।"]), ("sita phalam khadati", ["सीता फलम् खादति"]),
                                              ("krsna", ["कृष्ण"]), ("namaste", ["नमस्ते"]), ("desah", ["देशः"]), ("qwrtz", [])])
def test_plain_latin_letters_offer_real_words_first(client, typed, among):
    found = [r["deva"] for r in client.get("/text/readings", params={"q": typed}).json()["readings"]]
    assert found and set(among) <= set(found[:3])


@needs_data
def test_the_answer_of_a_review_card_can_be_shown_after_a_restart(client, monkeypatch):
    from datetime import date, timedelta

    from sanstok.learn import drills, record
    client.put("/words/gfha.n/practice")
    monkeypatch.setattr(record, "today", lambda: date.today() + timedelta(days=1))
    [card] = client.get("/review").json()["cards"]
    monkeypatch.setattr(drills, "_made", type(drills._made)())          # as after a new start
    assert client.get("/exercises/answer", params={"exercise_id": card["exercise"]["id"]}).status_code == 200

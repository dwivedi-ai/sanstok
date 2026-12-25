"""The core vocabulary is typed by hand; these tests catch slips of form.

What they do not cover: whether a gloss is right, whether the Hindi sounds natural, and whether an example is a good
sentence. Every sense says `reviewed: false` until a person who knows Sanskrit has read it.
"""

from __future__ import annotations

import re
from collections import Counter

import pytest

from gloss_files import SOURCES, entries, files, read, senses
from sanstok.contracts import NominalSpec, VerbSpec

SLP1 = re.compile(r"[aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh]+")
DEVA = re.compile(r"[\u0900-\u097F]")
LATIN = re.compile(r"[A-Za-z]")
CAPITAL_INSIDE = re.compile(r"[a-zāīūṛṃḥṅñṭḍṇśṣ][A-Z]")          # SLP1 left in an English text
POS = {"n", "adj", "pron", "num", "v", "ind", "name", "prefix"}
USAGE = {"classical", "modern", "disputed", "vedic", "technical"}
PREFIXES = {"pra", "parA", "apa", "sam", "anu", "ava", "nis", "dus", "vi", "A", "ni", "aDi", "api", "ati", "su", "ud", "aBi",
            "prati", "pari", "upa", "Srad",          # Srad is no upasarga, but joins the verb in the same way
            "svI", "spazwI"}                         # cvi words: to make one's own, to make clear
ENTRY = {"id", "lemma", "pos", "level", "topics", "checked", "senses"}
ENTRY_MORE = {"nominal", "verb", "present", "false_friend", "near", "related"}
SENSE = {"id", "hi", "en", "usage", "source", "hi_by", "reviewed"}
SENSE_MORE = {"cases", "note", "examples", "reviewed_by"}


def bad(items) -> None:
    found = list(items)
    assert not found, f"{len(found)}: {found[:15]}"


def pairs():
    """(id, {hi, en}) for every text shown to the reader."""
    for f in files().values():
        yield "about", f["about"]
    for e in entries():
        if "false_friend" in e:
            yield e["id"], e["false_friend"]
        for n in e.get("near", []):
            yield e["id"], n
        for s in e["senses"]:
            yield s["id"], s
            for x in (s.get("cases"), s.get("note"), *s.get("examples", [])):
                if x:
                    yield s["id"], x


def test_fields():
    bad(e["id"] for e in entries() if not ENTRY <= set(e) <= ENTRY | ENTRY_MORE)
    bad(s["id"] for _, s in senses() if not SENSE <= set(s) <= SENSE | SENSE_MORE)
    bad(e["id"] for e in entries() if not e["senses"] or not e["topics"] or e["level"] not in range(1, 6))


def test_ids_are_unique():
    bad(i for i, n in Counter(e["id"] for e in entries()).items() if n > 1)
    bad(e["id"] for e in entries() if [s["id"] for s in e["senses"]] != [f"{e['id']}#{n}" for n in range(1, len(e["senses"]) + 1)])


def test_id_says_what_the_word_is():
    for e in entries():
        if e["pos"] == "v":
            v = e["verb"]
            assert re.sub(r"\.\d$", "", e["id"]) == "-".join([*v["prefixes"], v["root"]]) + f".v{v['gana']}", e["id"]
        else:
            assert re.fullmatch(rf"{e['lemma']}\.{e['pos']}(\.\d)?", e["id"]), e["id"]


def test_part_of_speech():
    bad(e["id"] for e in entries() if e["pos"] not in POS)
    bad(e["id"] for e in entries() if ("verb" in e) != (e["pos"] == "v"))
    bad(e["id"] for e in entries() if ("nominal" in e) != (e["pos"] in {"n", "adj", "pron", "num", "name"}))


def test_nominals_fit_the_contract():
    for e in entries():
        if n := e.get("nominal"):
            spec = NominalSpec(pos=e["pos"], **n)
            assert spec.genders and len(set(spec.genders)) == len(spec.genders), e["id"]
            assert SLP1.fullmatch(spec.stem) and (not spec.feminine or SLP1.fullmatch(spec.feminine)), e["id"]
            if e["pos"] == "adj":
                assert spec.genders == ["m", "f", "n"] and spec.feminine, e["id"]


def test_verbs_fit_the_contract():
    for e in entries():
        if v := e.get("verb"):
            spec = VerbSpec(**v)
            assert spec.upadesha and spec.padas and set(spec.prefixes) <= PREFIXES, e["id"]
            assert (spec.derived == "causative") == e["id"].endswith(".2"), e["id"]
            assert (spec.derived == "desiderative") == e["id"].endswith(".3"), e["id"]
            assert e["present"][-1] in "ie", e["id"]


def test_sanskrit_is_slp1():
    bad(e["id"] for e in entries() if not SLP1.fullmatch(e["lemma"]) or not SLP1.fullmatch(e.get("present", "a")))
    bad((s["id"], x["sa"]) for _, s in senses() for x in s.get("examples", []) if not all(map(SLP1.fullmatch, x["sa"].split())))


def test_no_anusvara_before_a_stop_in_a_lemma():
    bad(e["id"] for e in entries() if re.search(r"M[kKgGcCjJwWqQtTdDpPbB]", e["lemma"]))


def test_hindi_and_english_are_there():
    bad((i, x) for i, x in pairs() if not DEVA.search(x["hi"]) or LATIN.search(x["hi"]))
    bad((i, x["en"]) for i, x in pairs() if not LATIN.search(x["en"]) or DEVA.search(x["en"]))
    bad((i, x["en"]) for i, x in pairs() if CAPITAL_INSIDE.search(x["en"]))
    bad((i, x) for i, x in pairs() for t in (x["hi"], x["en"]) if t != t.strip() or "  " in t or "{" in t)


def test_nobody_has_checked_it_yet():
    """A review by a person sets `reviewed: true` and names them in `reviewed_by`."""
    bad(s["id"] for _, s in senses() if s["reviewed"] != ("reviewed_by" in s) or s["hi_by"] != "sanstok")


def test_usage():
    bad(s["id"] for _, s in senses() if s["usage"] not in USAGE)
    bad(s["id"] for _, s in senses() if s["usage"] == "disputed" and "note" not in s)


def test_links_lead_somewhere():
    ids = {e["id"] for e in entries()}
    bad((e["id"], i) for e in entries() for i in [*e.get("related", []), *(n["id"] for n in e.get("near", []))] if i not in ids or i == e["id"])


def test_every_source_is_defined():
    known = read(SOURCES)
    assert all(set(s) == {"label", "url", "licence"} and all(s.values()) for s in known.values())
    used = {i for e in entries() for i in e["checked"]}
    for _, s in senses():
        for src in (s["source"], *(x["source"] for x in s.get("examples", []) if "source" in x)):
            assert src["where"], s["id"]
            used.add(src["id"])
    assert used == set(known)


def test_a_borrowed_example_names_its_source():
    bad(s["id"] for _, s in senses() for x in s.get("examples", []) if not x["composed"] and "source" not in x)


@pytest.mark.parametrize("pos, least", [("v", 300), ("n", 700), ("adj", 150), ("ind", 100)])
def test_there_is_enough(pos: str, least: int):
    assert sum(e["pos"] == pos for e in entries()) >= least


def test_feminines_that_the_first_draft_had_wrong():
    """Vaidya gives -I for all three (f. kI); the -ika words follow 4.1.15."""
    wanted = {"AvaSyaka.adj": "AvaSyakI", "lOkika.adj": "lOkikI", "DArmika.adj": "DArmikI"}
    assert {e["id"]: e["nominal"]["feminine"] for e in entries() if e["id"] in wanted} == wanted

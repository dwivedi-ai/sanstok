"""Every file of content/rules is well formed and every reference in it leads somewhere.

This does not show that a claim is true: it checks form, sources named, sutra text, ids and links.
"""

from __future__ import annotations

import re
from collections import Counter

import pytest
from rule_files import CARDS, FRAMES, FRIENDS, NAME_ID, RULES, SUTRA_ID, VERB_ID, WORD_ID, load, roots, sources, sutras
from vidyut.lipi import Scheme, transliterate

DEVA = re.compile(r"[\u0900-\u097f]")
CARD_KEYS = {"id", "level", "title", "sutra", "say", "detail", "examples", "wrong", "disputed", "sources", "see", "covers"}
FRAME_KEYS = {"id", "same", "means", "derived", "pada", "voice", "position", "rules", "frames", "passive", "note", "examples", "sources"}
FRIEND_KEYS = {"word", "forms", "kind", "hindi", "sanskrit", "also", "warn", "say", "instead", "sources"}
CARD_IDS = {card["id"] for _, card in CARDS}
COVERED = {other for _, card in CARDS for other in card.get("covers", [])}
KNOWN = CARD_IDS | COVERED

each_card = pytest.mark.parametrize("card", [c for _, c in CARDS], ids=[c["id"] for _, c in CARDS])
each_frame = pytest.mark.parametrize("entry", [f for _, f in FRAMES], ids=[f["id"] for _, f in FRAMES])
each_friend = pytest.mark.parametrize("friend", [f for _, f in FRIENDS], ids=[f["word"] for _, f in FRIENDS])


def bilingual(value: dict[str, str]) -> None:
    assert set(value) == {"hi", "en"}
    assert DEVA.search(value["hi"]), value
    assert re.search("[A-Za-z]", value["en"]), value
    assert value["hi"].strip() == value["hi"] and value["en"].strip() == value["en"]
    assert not re.search(r"[{}|]|\bTODO\b", value["hi"] + value["en"]), value


def cited(refs: list[str]) -> None:
    assert refs
    for ref in refs:
        name, _, where = ref.partition(" ")
        assert name in sources(), f"{name} is not in content/sources/library_grammar.yaml"
        numbers = SUTRA_ID.findall(where) if name in {"sutrapatha", "kashika", "kaumudi"} else []
        assert all(n in sutras() for n in numbers), ref


def well_made(example: dict[str, object]) -> None:
    assert DEVA.search(str(example["sa"]))
    assert not re.search("[A-Za-z]", str(example["sa"])), example
    bilingual({"hi": str(example["hi"]), "en": str(example["en"])})
    assert ("source" in example) != bool(example.get("composed")), f"either sourced or composed: {example}"
    if "source" in example:
        cited([str(example["source"])])


@each_card
def test_card(card: dict) -> None:
    assert set(card) <= CARD_KEYS and {"id", "level", "title", "say", "sources"} <= set(card)
    assert SUTRA_ID.fullmatch(card["id"]) or NAME_ID.fullmatch(card["id"])
    assert card["level"] in range(1, 6)
    for key in ("title", "say", "detail", "disputed"):
        if key in card:
            bilingual(card[key])
    for example in [*card.get("examples", []), *card.get("wrong", [])]:
        well_made(example)
    cited(card["sources"])


@each_card
def test_sutra_text(card: dict) -> None:
    """The sutra shown is the text of the sutra file, and belongs to this card."""
    if SUTRA_ID.fullmatch(card["id"]):
        assert transliterate(card["sutra"], Scheme.Devanagari, Scheme.Slp1) == sutras()[card["id"]]
    elif "sutra" in card:
        shown = transliterate(card["sutra"], Scheme.Devanagari, Scheme.Slp1)
        assert shown in {sutras()[n] for n in card["covers"] if n in sutras()}


@each_card
def test_card_links(card: dict) -> None:
    assert card["id"] not in card.get("see", [])
    assert [i for i in card.get("see", []) if i not in KNOWN] == []
    assert [i for i in card.get("covers", []) if SUTRA_ID.fullmatch(i) and i not in sutras()] == []


def test_ids_are_unique() -> None:
    assert [i for i, n in Counter(c["id"] for _, c in CARDS).items() if n > 1] == []
    covers = Counter(i for _, c in CARDS for i in c.get("covers", []))
    assert [i for i, n in covers.items() if n > 1] == [], "explained on two cards"
    assert CARD_IDS & COVERED == set(), "has a card of its own"


def test_promised_ids_exist() -> None:
    readme = (RULES / "README.md").read_text(encoding="utf-8")
    promised = {i for i in re.findall(r"`([a-z]+\.[a-z0-9-]+)`", readme) if not re.search(r"\.(yaml|tsv|library)$", i)}
    assert len(promised) > 90
    assert promised - KNOWN == set()


def test_the_list_in_the_readme_is_current() -> None:
    listed = (RULES / "README.md").read_text(encoding="utf-8").partition("## All cards")[2]
    assert set(re.findall(r"`([a-z]+\.[a-z0-9-]+|\d\.\d\.\d+)`", listed)) == CARD_IDS


@each_frame
def test_frame_entry(entry: dict) -> None:
    assert set(entry) <= FRAME_KEYS and {"id", "means", "frames", "sources"} <= set(entry)
    bilingual(entry["means"])
    if "note" in entry:
        bilingual(entry["note"])
    assert entry.get("derived", "") in {"", "causative", "desiderative", "intensive"}
    assert entry.get("pada") in {None, "P", "A"}
    assert [r for r in entry.get("rules", []) if r not in KNOWN] == []
    assert all(0 <= i < len(entry["frames"]) for i in entry.get("passive", []))
    for example in entry.get("examples", []):
        well_made(example)
    cited(entry["sources"])


@each_frame
def test_frame_cases(entry: dict) -> None:
    questions = load("questions.yaml")
    assert entry["frames"] or "note" in entry        # a verb without an object says so
    for frame in entry["frames"]:
        assert set(frame) <= {"role", "cases", "ask", "required", "status", "note"}
        assert frame["cases"] and set(frame["cases"]) <= set(range(1, 9))
        assert len(set(frame["cases"])) == len(frame["cases"])
        assert frame["status"] in {"rule", "attested", "disputed"}
        if isinstance(frame["ask"], str):
            assert frame["ask"] in questions
        else:
            bilingual(frame["ask"])
        if "note" in frame:
            bilingual(frame["note"])


@each_frame
def test_frame_names_a_real_word(entry: dict) -> None:
    extra = set(load("roots.yaml")["extra"])
    for entry_id in [entry["id"], *entry.get("same", [])]:
        name = entry_id.partition("#")[0]
        verb = VERB_ID.fullmatch(name)
        if not verb:
            assert WORD_ID.fullmatch(name), name
            continue
        bare = f"{verb['root']}.v{verb['gana']}"
        assert (verb["root"], verb["gana"]) in roots() or bare in extra, name


def test_frame_ids_are_unique() -> None:
    ids = Counter(i for _, f in FRAMES for i in [f["id"], *f.get("same", [])] for i in [(i, f.get("derived", ""))])
    assert [i for i, n in ids.items() if n > 1] == []


@pytest.mark.parametrize("name", ["transitive", "intransitive", "both", "prefixed_transitive", "prefixed_intransitive"])
def test_root_lists_name_real_roots(name: str) -> None:
    data = load("roots.yaml")
    for entry_id in data[name]:
        verb = VERB_ID.fullmatch(entry_id)
        assert verb and ((verb["root"], verb["gana"]) in roots() or entry_id in data["extra"]), entry_id


@each_friend
def test_false_friend(friend: dict) -> None:
    assert set(friend) <= FRIEND_KEYS
    assert friend["kind"] in {"meaning", "gender"}
    assert friend["warn"] in {"always", "ask", "gender"}
    for key in ("hindi", "sanskrit", "say"):
        bilingual(friend[key])
    cited(friend["sources"])


def test_every_source_has_a_link_and_a_licence() -> None:
    for name, item in sources().items():
        assert NAME_ID.fullmatch(f"x.{name}".replace("_", "-")), name
        assert item["label"] and item["licence"] and item["url"].startswith("https://"), name


def test_no_borrowed_sentences() -> None:
    """Dwivedi, Charudeva Shastri and the CSU guide are cited for a point, never as the source of a sentence."""
    everything = [e for _, i in [*CARDS, *FRAMES] for e in [*i.get("examples", []), *i.get("wrong", [])]]
    assert [e for e in everything if str(e.get("source", "")).split(" ")[0] in {"dwivedi", "charudeva", "csu"}] == []

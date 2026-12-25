"""Are the cited dictionary pages real, and can every word of every example be formed? Needs the downloaded data."""

from __future__ import annotations

import pytest

from gloss_files import DATA, dcs_ids, entries, fold, senses, vaidya

needs_sources = pytest.mark.skipif(not (DATA / "sources/vaidya/lrv.txt").exists() or not (DATA / "sources/dcs-lookup/dictionary.csv").exists(),
                                   reason="data/sources is not downloaded")
needs_vidyut = pytest.mark.skipif(not (DATA / "vidyut/kosha").exists(), reason="data/vidyut is not downloaded")


@needs_sources
def test_cited_pages_of_vaidya():
    wrong = []
    for _, s in senses():
        if s["source"]["id"] == "vaidya":
            word, page = s["source"]["where"].split(",")[0], s["source"]["where"].partition("p. ")[2]
            if word not in vaidya() and fold(word) not in vaidya() or page and page not in vaidya()[fold(word)]:
                wrong.append((s["id"], s["source"]["where"]))
    assert not wrong


@needs_sources
def test_cited_numbers_of_the_dcs_word_list():
    assert not [s["id"] for _, s in senses() if s["source"]["id"] == "dcs_lookup" and s["source"]["where"] not in dcs_ids()]


@needs_vidyut
def test_words_of_the_examples_exist():
    import forms_of_entries as fe
    unknown = [(s["id"], w) for _, s in senses() for x in s.get("examples", []) for w in x["sa"].split() if not fe.known(fold(w))]
    assert not unknown


@needs_vidyut
def test_present_can_be_formed():
    import forms_of_entries as fe
    assert not [e["id"] for e in entries() if e["pos"] == "v" and fold(e["present"]) not in fe.present(e["verb"])]

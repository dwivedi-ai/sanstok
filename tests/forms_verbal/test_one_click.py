"""The one-click view: complete, bilingual, consistent, in the learner's order, and quick.

Not covered: whether the Hindi and English read well, and whether each word made by rule is a word people use.
"""

from __future__ import annotations

import time

import pytest

from sanstok import forms
from sanstok.contracts import Bi, Entry, Family, Features, NominalSpec, Sense, Source, sa

from verb_boxes import verb

VERBS = ("paW.1", "A-gam.1", "kf.8", "BU.1", "dA.3", "pra-vac.2", "laB.1", "cint.10", "vid.2", "ud-sTA.1", "Sru.1", "alam-kf.8", "krI.9",
         "tud.6", "div.4", "ruD.7", "aDi-i.2", "kf.8+causative", "jYA.9+desiderative")
SENSE = Sense(id="1", en="go", hi="जाना", source=Source(id="test"))


def entry(name: str) -> Entry:
    return Entry(id=name, lemma=sa(name.split("+")[0].split(".")[0].replace("-", "")), pos="v", verb=verb(name), senses=[SENSE])


def filled(text: Bi) -> bool:
    return bool(text.hi.strip() and text.en.strip())


@pytest.fixture(params=VERBS, scope="module")
def family(request) -> Family:
    return forms.family(entry(request.param))


def test_everything_points_somewhere(family: Family):
    ids = [t.id for t in family.tables]
    assert len(ids) == len(set(ids))
    assert len({t.id for t in family.transformations}) == len(family.transformations)
    assert all(t.table in ids for t in family.transformations if t.table)


def test_both_languages(family: Family):
    for button in family.transformations:
        assert filled(button.title) and filled(button.explain) and button.sample.text.slp1
        assert not button.sample.note or filled(button.sample.note)
    for table in family.tables:
        assert filled(table.title) and filled(table.explain)
        assert all(filled(x) for x in (*table.rows, *table.columns))
        assert len(table.cells) == len(table.rows) and all(len(row) == len(table.columns) for row in table.cells)


def test_no_empty_table(family: Family):
    assert all(any(cell.forms for row in table.cells for cell in row) for table in family.tables)


def test_sample_is_in_its_table(family: Family):
    tables = {t.id: t for t in family.tables}
    for button in family.transformations:
        if button.table:
            inside = {f.text.slp1 for row in tables[button.table].cells for cell in row for f in cell.forms}
            assert button.sample.text.slp1 in inside


def test_easy_things_come_first(family: Family):
    levels = [t.level for t in family.transformations]
    assert levels == sorted(levels)


def test_a_beginner_sees_four_tenses():
    first = [t for t in forms.family(entry("paW.1")).transformations if t.level == 1]
    assert [t.id for t in first] == ["lat", "lan", "lrt", "lot"]
    assert [t.title.en for t in first] == ["Present", "Past", "Future", "Command and request"]


def test_all_ten_tenses_and_the_other_groups():
    tenses = ("lat", "lan", "lrt", "lot", "vidhilin", "lit", "lut", "lun", "lrn", "ashirlin")
    ids = {t.id for t in forms.family(entry("kf.8")).transformations}
    assert set(tenses) <= ids and {f"passive.{x}" for x in tenses} <= ids
    assert {"ta", "tavat", "at", "ana", "ya_passive", "syat", "syamana", "tavya", "aniya", "ya_gerundive", "tva", "tum",
            "ana_noun", "ti_noun", "tr", "aka", "causative", "desiderative", "wish", "wishing"} <= ids


def test_passive_or_impersonal():
    """3.4.69: a verb with an object has a passive, one without has the impersonal."""
    read, sit = ({t.id for t in forms.family(entry(x)).transformations} for x in ("paW.1", "SI.2"))
    assert "passive.lat" in read and "impersonal" not in read
    assert "impersonal" in sit


def test_prefix_decides_the_word_for_having_done():
    """7.1.37: -ya with a prefix, -tvA without."""
    plain, prefixed = ({t.id for t in forms.family(entry(x)).transformations} for x in ("gam.1", "A-gam.1"))
    assert "tva" in plain and "ya_absolutive" not in plain
    assert "ya_absolutive" in prefixed and "tva" not in prefixed


@pytest.mark.parametrize("pos, lemma", [("ind", "ca"), ("prefix", "pra")])
def test_words_that_never_change(pos: str, lemma: str):
    found = forms.family(Entry(id=f"{lemma}.{pos}", lemma=sa(lemma), pos=pos, senses=[SENSE]))
    assert found.tables == [] and [t.sample.text.slp1 for t in found.transformations] == [lemma]


@pytest.mark.parametrize("pos", ["v", "n", "adj"])
def test_word_without_a_spec_is_not_called_unchanging(pos: str):
    """The dictionary has verbs whose root it could not place. They do change; we just cannot show how."""
    word = Entry(id=f"mudray.{pos}", lemma=sa("mudray"), pos=pos, senses=[SENSE])
    button, = forms.family(word).transformations
    assert button.id == "unknown" and "never" not in button.title.en
    assert "never" not in forms.explain(word, Features(pos=pos)).simple.en


def test_noun_uses_the_nominal_package():
    found = forms.family(Entry(id="deva.n", lemma=sa("deva"), pos="n", nominal=NominalSpec(stem="deva", genders=["m"]), senses=[SENSE]))
    assert [t.id for t in found.tables] == ["m"] and found.transformations


def test_shared_tables_stay_as_they_were():
    """The nominal package hands out the same table to everyone; the view must label copies."""
    spec = forms.participle(verb("liK.6"), "ta")
    before = [t.model_dump() for t in forms.decline(spec)]
    forms.family(entry("liK.6"))
    assert [t.model_dump() for t in forms.decline(spec)] == before


def test_second_click_is_quick():
    word = entry("nI.1")
    forms.family(word)
    start = time.perf_counter()
    forms.family(word)
    assert time.perf_counter() - start < 0.1


def test_roots_that_look_the_same():
    """Several roots are spelled vid; a writer who types it means 'know' first (note 04 §1)."""
    found = forms.analyse_verb_root("vid")
    assert found[0].gana == 2 and {spec.gana for spec in found} >= {2, 4, 6, 7}
    assert all(spec.upadesha and spec.padas for spec in found)
    assert forms.analyse_verb_root("zzz") == []


def test_cells_can_be_explained():
    """Every cell carries enough features to ask `explain` about it."""
    word = entry("A-gam.1")
    for table in forms.family(word).tables:
        cell = next(c for row in table.cells for c in row if c.forms)
        assert forms.explain(word, cell.features).form.text == cell.forms[0].text


def test_unknown_question():
    with pytest.raises(ValueError):
        forms.explain(entry("gam.1"), Features(pos="v"))


@pytest.mark.parametrize("name", VERBS)
def test_buttons_alone_equal_the_full_view(name):
    """A screen first asks for the buttons, then for one table at a time; nothing may differ from the whole family."""
    word = entry(name)
    whole = forms.family(word)
    tables = {t.id: t for t in whole.tables}
    for upto in (3, 5):
        light = forms.family(word, upto=upto, tables=False)
        assert light.tables == []
        assert light.transformations == [b for b in whole.transformations if b.level <= upto]
    for button in whole.transformations:
        assert button.table is None or forms.table(word, button.table) == tables[button.table]


def test_the_passive_speaks_of_what_is_done():
    """Not the "went, read" or "Do!" of the active: paWyate is "is read" (note 05, section 3)."""
    buttons = {t.id: t for t in forms.family(entry("paW.1")).transformations if t.id.startswith("passive.")}
    assert (buttons["passive.lan"].title.hi, buttons["passive.lan"].title.en) == ("किया गया", "was done")
    active = {t.explain.en for t in forms.family(entry("paW.1")).transformations if t.group == "tense"}
    for button in buttons.values():
        assert "done" in button.title.en and "किया" in button.title.hi and "agree" in button.explain.en
        assert button.explain.en not in active and "Name in grammar" in button.explain.en

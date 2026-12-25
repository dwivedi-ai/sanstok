"""Tables, explanations and one-click changes as the learner gets them."""

from __future__ import annotations

import re
import time
from pathlib import Path

import pytest

from sanstok.contracts import Entry, Features, NominalSpec, Sense, Source, sa
from sanstok.forms.nominal import (decline, decline_cell, explain_nominal, nominal_transformations, stem_class,
                                   stem_classes)
from sanstok.forms.nominal import texts
from sanstok.paths import data_dir

SUTRAS = data_dir() / "vidyut/prakriya/sutrapatha.tsv"
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
LATIN = re.compile(r"[A-Za-z]")

# One word or more for every class, so that together they reach every table and note.
WORDS = [
    ("rAma", "n", "m"), ("phala".replace("ph", "P"), "n", "n"), ("mAlA", "n", "f"), ("viSvapA", "n", "m"), ("hAhA", "n", "m"),
    ("ambA", "n", "f"), ("kavi", "n", "m"), ("mati", "n", "f"), ("vAri", "n", "n"), ("Suci", "adj", "mfn"), ("guru", "adj", "mfn"),
    ("Denu", "n", "f"), ("maDu", "n", "n"), ("nadI", "n", "f"), ("lakzmI", "n", "f"), ("SrI", "n", "f"), ("DI", "n", "f"),
    ("suDI", "adj", "mfn"), ("senAnI", "n", "m"), ("praDI", "n", "m"), ("yayI", "n", "m"), ("vaDU", "n", "f"), ("BU", "n", "f"),
    ("suBrU", "n", "f"), ("KalapU", "adj", "mfn"), ("punarBU", "n", "f"), ("hUhU", "n", "m"), ("kartf", "adj", "mfn"),
    ("pitf", "n", "m"), ("mAtf", "n", "f"), ("nf", "n", "m"), ("rAjan", "n", "m"), ("Atman", "n", "m"), ("nAman", "n", "n"),
    ("pUzan", "n", "m"), ("vftrahan", "n", "m"), ("guRin", "adj", "mfn"), ("DImat", "adj", "mfn"), ("mahat", "adj", "mfn"),
    ("manas", "n", "n"), ("candramas", "n", "m"), ("havis", "n", "n"), ("Sreyas", "adj", "mfn"), ("vidvas", "adj", "mfn"),
    ("pratyac", "adj", "mfn"), ("tiryac", "adj", "mfn"), ("udac", "adj", "mfn"), ("vAc", "n", "f"), ("marut", "n", "m"),
    ("diS", "n", "f"), ("gir", "n", "f"), ("samrAj", "n", "m"), ("druh", "n", "m"), ("duh", "n", "m"), ("upAnah", "n", "f"),
    ("ASis", "n", "f"), ("BAs", "n", "f"), ("catuzpAd", "adj", "mfn"), ("takz", "n", "m"), ("kruYc", "n", "m"),
    ("saKi", "n", "m"), ("pati", "n", "m"), ("BU-pati", "n", "m"), ("krozwu", "n", "m"), ("strI", "n", "f"), ("paTin", "n", "m"),
    ("puMs", "n", "m"), ("ahan", "n", "n"), ("Svan", "n", "m"), ("yuvan", "adj", "mfn"), ("maGavan", "n", "m"), ("arvan", "n", "m"),
    ("ap", "n", "f"), ("anaquh", "n", "m"), ("div", "n", "f"), ("doz", "n", "m"), ("akzi", "n", "n"), ("jarA", "n", "f"),
    ("nirjara", "n", "m"), ("ajara", "adj", "mfn"), ("uSanas", "n", "m"), ("go", "n", "mf"), ("dyo", "n", "f"), ("nO", "n", "f"),
    ("rE", "n", "m"), ("pAda", "n", "m"), ("hfdaya", "n", "n"), ("niSA", "n", "f"), ("mAsa", "n", "m"), ("sAnu", "n", "mn"),
    ("maDyAhna", "n", "m"), ("cora-Baya", "n", "n"), ("asmad", "pron", "mfn"), ("yuzmad", "pron", "mfn"), ("tad", "pron", "mfn"),
    ("etad", "pron", "mfn"), ("yad", "pron", "mfn"), ("kim", "pron", "mfn"), ("idam", "pron", "mfn"), ("adas", "pron", "mfn"),
    ("ena", "pron", "mfn"), ("Bavat", "pron", "mf"), ("sarva", "pron", "mfn"), ("anya", "pron", "mfn"), ("pUrva", "pron", "mfn"),
    ("nema", "pron", "mfn"), ("kiMcit", "pron", "mfn"), ("uBa", "pron", "mfn"), ("uBaya", "pron", "mfn"), ("kati", "pron", "mfn"),
    ("praTama", "adj", "mfn"), ("dvitIya", "adj", "mfn"), ("eka", "num", "mfn"), ("dvi", "num", "mfn"), ("tri", "num", "mfn"),
    ("catur", "num", "mfn"), ("paYcan", "num", "mfn"), ("zaz", "num", "mfn"), ("azwan", "num", "mfn"), ("zoqaSan", "num", "mfn"),
    ("viMSati", "num", "f"), ("ekASIti", "num", "f"), ("Sata", "num", "n"), ("sahasra", "num", "n"),
]
WITH_CLASS = [("gacCat", "at"), ("tudat", "at_both"), ("kurvat", "at_weak"), ("dadat", "at_redup"), ("yAt", "at_both")]


def entry(stem: str, pos: str, genders: str, klass: str = "", hi: str = "अर्थ", en: str = "meaning") -> Entry:
    return Entry(id=f"{stem}.{pos}", lemma=sa(stem.replace("-", "")), pos=pos,
                 nominal=NominalSpec(stem=stem, pos=pos, genders=list(genders), klass=klass),
                 senses=[Sense(id="1", hi=hi, en=en, source=Source(id="test"))])


ENTRIES = [entry(*w) for w in WORDS] + [entry(s, "adj", "mfn", k) for s, k in WITH_CLASS]
IDS = [e.id for e in ENTRIES]


def bilingual(text) -> bool:
    return bool(DEVANAGARI.search(text.hi)) and bool(LATIN.search(text.en)) and not DEVANAGARI.search(text.en)


@pytest.mark.parametrize("word", ENTRIES, ids=IDS)
def test_tables_are_complete_and_bilingual(word):
    tables = decline(word.nominal)
    assert [t.id for t in tables] == (["mfn"] if tables[0].id == "mfn" else word.nominal.genders)
    for table in tables:
        assert (len(table.rows), len(table.columns)) == (8, 3) and all(len(row) == 3 for row in table.cells)
        assert bilingual(table.title) and bilingual(table.explain)
        cells = [cell for row in table.cells for cell in row]
        assert any(cell.forms for cell in cells)
        for cell in cells:
            assert bilingual(cell.label)
            texts_ = [f.text.slp1 for f in cell.forms]
            assert len(set(texts_)) == len(texts_) and not any("-" in t or "+" in t for t in texts_)
            if cell.forms and cell.forms[0].status == "rare":
                assert cell.forms[0].note, "a rare form needs a word of explanation"
            assert all(f.rules for f in cell.forms) and all(bilingual(f.note) for f in cell.forms if f.note)


@pytest.mark.parametrize("word", ENTRIES, ids=IDS)
def test_every_form_can_be_explained(word):
    """The steps lead from the stem to exactly this form, each beginning where the last one ended."""
    for table in decline(word.nominal):
        for row in table.cells:
            for form in (form for cell in row for form in cell.forms):
                told = explain_nominal(word, form.features, form.text.slp1)
                assert told.form.text == form.text and told.steps[-1].after == form.text
                assert bilingual(told.simple) and form.text.deva in told.simple.hi
                assert told.parts and all(meaning.hi and meaning.en for _, meaning in told.parts)
                states = [(s.before.slp1, s.after.slp1) for s in told.steps]
                for (before, after), (then, _) in zip(states, states[1:], strict=False):
                    assert then in (after, before) or then.replace(" + ", "") == after.replace(" + ", "") or " + " in then


def test_an_explanation_word_for_word():
    told = explain_nominal(entry("rAma", "n", "m", hi="राम", en="Rama"), Features(pos="n", gender="m", case=3, number=1))
    assert [(s.rule and s.rule.id, s.after.slp1) for s in told.steps] == [
        ("4.1.2", "rAma + A"), ("7.1.12", "rAma + ina"), ("6.1.87", "rAmena"), ("8.4.2", "rAmeRa")]
    assert told.simple.hi == "“रामेण” यानी “राम से, राम के द्वारा”; यहाँ बात एक की है।"
    assert told.simple.en == "“rāmeṇa” means “by or with Rama”; it speaks of one."


def test_explaining_a_comparative_starts_from_the_plain_word():
    told = explain_nominal(entry("guru", "adj", "mfn"), Features(pos="adj", gender="f", case=1, number=1, degree="comparative"))
    assert told.form.text.slp1 == "garIyasI" and told.steps[0].before.slp1 == "guru"


def test_what_does_not_exist_is_refused():
    with pytest.raises(ValueError):
        explain_nominal(entry("asmad", "pron", "mfn"), Features(pos="pron", case=8, number=1))
    with pytest.raises(ValueError):
        explain_nominal(entry("rAma", "n", "m"), Features(pos="n", gender="m", case=3, number=1), "rAmena")


@pytest.mark.parametrize("word", ENTRIES, ids=IDS)
def test_one_click_changes(word):
    changes = nominal_transformations(word)
    tables = {t.id for t in decline(word.nominal)}
    assert len({t.id for t in changes}) == len(changes) and any(t.group == "case" for t in changes)
    for change in changes:
        assert bilingual(change.title) and bilingual(change.explain)
        assert change.table is None or change.table in tables
        assert all(rule.id in texts.rules() for rule in change.sample.rules)


CHANGES = [
    ("bAlaka", "n", "m", "feminine", "bAlikA"), ("guRa", "n", "m", "having", "guRavAn"), ("budDi", "n", "f", "having", "budDimAn"),
    ("yaSas", "n", "n", "having", "yaSasvAn"), ("vidyut", "n", "f", "having", "vidyutvAn"), ("putra", "n", "m", "like", "putravat"),
    ("grAma", "n", "m", "from", "grAmataH"), ("mfdu", "adj", "mfn", "tva", "mfdutvam"), ("mfdu", "adj", "mfn", "ta", "mfdutA"),
    ("maDura", "adj", "mfn", "adverb", "maDuram"), ("mfdu", "adj", "mfn", "comparative", "mfdutaraH"),
    ("paYcan", "num", "mfn", "ordinal", "paYcamaH"), ("paYcan", "num", "mfn", "times", "paYcakftvaH"),
    ("dvi", "num", "mfn", "times", "dviH"), ("zaz", "num", "mfn", "times", "zawkftvaH"), ("zaz", "num", "mfn", "ways", "zoQA"),
    ("eka", "num", "mfn", "times", "sakft"), ("catur", "num", "mfn", "ways", "caturDA"),
]


@pytest.mark.parametrize("stem,pos,genders,key,expected", CHANGES)
def test_examples_from_the_notes(stem, pos, genders, key, expected):
    """Note 05 sections 6 and 9; note 08, table after A3."""
    found = {t.id: t.sample.text.slp1 for t in nominal_transformations(entry(stem, pos, genders))}
    assert found[key] == expected


def test_every_class_has_a_description():
    classes = stem_classes()
    assert all(bilingual(text) for text in classes.values())
    assert {stem_class(e.nominal) for e in ENTRIES} <= set(classes)


def test_rules_have_text_in_both_languages_and_exist():
    rules = texts.rules()
    assert all(bilingual(say) and kind in ("ending", "stem", "word", "why") for kind, say in rules.values())
    if not SUTRAS.exists():
        pytest.skip("sutra list not downloaded")
    known = {line.split("\t")[0] for line in SUTRAS.read_text(encoding="utf-8").splitlines()}
    assert set(rules) <= known


# ------------------------------------------------------------------ one number, several genders, compounds

def words(stem: str, gender: str, case: int, number: int, **spec) -> list[str]:
    return [f.text.slp1 for f in decline_cell(NominalSpec(stem=stem, **{"genders": [gender], **spec}), gender, case, number)]


def test_words_of_one_number():
    assert words("ap", "f", 1, 1) == [] and words("ap", "f", 1, 3) == ["ApaH"]
    assert words("dvi", "m", 1, 1, pos="num") == [] and words("dvi", "m", 1, 2, pos="num") == ["dvO"]
    dara = NominalSpec(stem="dAra", genders=["m"], only_number=3)
    assert decline_cell(dara, "m", 1, 3)[0].status == "usual"
    single = decline_cell(dara, "m", 1, 1)[0]                 # not wrong, only unusual
    assert single.status == "rare" and single.note


def test_words_with_several_genders():
    assert [t.id for t in decline(NominalSpec(stem="go", genders=["m", "f"]))] == ["m", "f"]
    assert words("sAnu", "n", 4, 1, genders=["m", "n"])[:2] == ["sAnune", "sAnave"]           # 7.1.74
    assert words("vAri", "n", 4, 1) == ["vAriRe"]
    assert words("Suci", "n", 4, 1, pos="adj") == ["Sucine", "Sucaye"]


def test_n_across_the_joint_of_a_compound():
    """8.4.11: optional; 8.4.12, 8.4.13: always after one syllable or with a guttural (Kashika)."""
    assert words("cora-Baya", "n", 3, 1) == ["coraBayeRa", "coraBayena"]
    assert words("coraBaya", "n", 3, 1) == ["coraBayeRa"]
    assert words("vftra-han", "m", 1, 2) == ["vftrahaRO"]
    assert words("citraBAnu", "m", 7, 1) == ["citraBAnO"]                                    # its own n never changes


def test_pati_in_a_compound():
    assert words("pati", "m", 3, 1)[0] == "patyA" and words("BU-pati", "m", 3, 1) == ["BUpatinA"]


def test_speed():
    specs = [NominalSpec(stem=f"{c}ama{k}a", pos="adj", genders=["m", "f", "n"]) for c in "kgjdbs" for k in "lnyv"]
    decline(specs[0])
    start = time.perf_counter()
    for spec in specs[1:]:
        decline(spec)
    assert (time.perf_counter() - start) / (len(specs) - 1) / 3 < 0.020


def test_short_stems_are_usual_only_where_texts_use_them():
    """Corpus counts, non-Vedic: hRdi 536, niSi 406, mAsi 257; hRtsu 1 against hRdayeSu 12."""
    def cell(stem, gender, case, number):
        forms = decline_cell(NominalSpec(stem=stem, genders=[gender]), gender, case, number)
        return [(f.text.slp1, f.status) for f in forms]
    assert cell("hfdaya", "n", 7, 1) == [("hfdi", "usual"), ("hfdaye", "usual")]
    assert cell("hfdaya", "n", 7, 3) == [("hfdayezu", "usual"), ("hftsu", "permitted")]
    assert cell("niSA", "f", 7, 1)[0] == ("niSi", "usual")
    assert all(status == "permitted" for _, status in cell("niSA", "f", 7, 3)[1:])


def test_a_word_that_only_the_rule_makes_is_marked():
    """Counts of the Digital Corpus of Sanskrit: guRavat 284, putratva 65; bAlakatA, bAlakavat "having a boy" and nadItA never."""
    def marks(stem, genders):
        return {t.id: t.sample.status for t in nominal_transformations(entry(stem, "n", genders))}

    assert marks("guRa", "m")["having"] == marks("putra", "m")["tva"] == "usual"
    boy = marks("bAlaka", "m")
    assert boy["having"] == boy["ta"] == marks("nadI", "f")["ta"] == "rare"


@pytest.mark.parametrize("stem", ["deva", "jana", "banDu"])
def test_words_in_ta_that_mean_something_else_are_not_offered(stem):
    """devatA is "deity", not "being a god" (5.4.27 devAt tal); janatA is "people", a crowd (4.2.43)."""
    found = {t.id for t in nominal_transformations(entry(stem, "n", "m"))}
    assert "tva" in found and "ta" not in found


def test_no_having_on_a_word_that_says_having():
    """No second suffix of the same sense: verse in the Bhashya on 5.2.94 (tapasvin, not tapasvimat)."""
    assert "having" not in {t.id for t in nominal_transformations(entry("tapasvin", "n", "m"))}

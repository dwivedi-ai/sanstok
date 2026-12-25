"""Parts that need no data: keys, prefixes, merging, aliases."""

from importlib.resources import files

import pytest

from sanstok.dictionary import keys, merge, prefixes
from sanstok.dictionary.records import RawSense, Row


@pytest.mark.parametrize(("one", "other"), [
    ("saMDi", "sanDi"), ("saNkzepa", "saMkzepa"), ("ardDa", "arDa"), ("Darmma", "Darma"), ("jalam", "jalaM"), ("punar", "punaH"), ("kxp", "kfp"),
    ("gacCati", "gaCati"),
])
def test_fold_joins_spellings_of_one_word(one, other):
    assert keys.fold(one) == keys.fold(other)


@pytest.mark.parametrize(("one", "other"), [("kula", "kUla"), ("dina", "dIna"), ("bala", "bAla"), ("Sakala", "sakala"), ("pAda", "pada")])
def test_fold_keeps_different_words_apart(one, other):
    assert keys.fold(one) != keys.fold(other)


@pytest.mark.parametrize(("typed", "slp1"), [
    ("krishna", "kfzRa"), ("krsna", "kfzRa"), ("shiva", "Siva"), ("gyan", "jYAna"), ("jnana", "jYAna"), ("vidya", "vidyA"), ("lakshmi", "lakzmI"),
    ("sanskrit", "saMskfta"), ("chhatra", "CAtra"), ("yog", "yoga"), ("buddhi", "budDi"), ("ramah", "rAmaH"),
])
def test_skeleton_meets_what_people_type(typed, slp1):
    assert keys.latin_skeleton(typed) == keys.skeleton(slp1)


@pytest.mark.parametrize(("query", "term"), [("To go (away)", "go"), ("the sun", "sun"), ("a king", "king"), ("Colour", "colour"), ("color", "colour")])
def test_english_key(query, term):
    assert keys.english(query) == term


def test_word_forms_in_the_two_languages():
    assert "tree" in keys.english_variants("trees")
    assert "run" in keys.english_variants("running")
    assert "लड़का".replace("ड़", "ड") in keys.hindi_variants(keys.hindi("लड़के")) or keys.hindi("लड़का") in keys.hindi_variants(keys.hindi("लड़के"))
    assert keys.hindi("सुन्दर") == keys.hindi("सुंदर")
    assert keys.hindi("पढ़ना") == keys.hindi("पढ़ना")


def test_prefixes():
    assert prefixes.split_group("samA") == ("sam", "A")
    assert prefixes.canonical("ut") == "ud"
    assert "saNgam" in prefixes.join("sam", "gam")


@pytest.mark.parametrize(("joined", "parts"), [
    ("samalam", ("sam", "alam")), ("anuvazaw", ("anu", "vazaw")), ("aBiSrad", ("aBi", "Srat")), ("upopa", ("upa", "upa")), ("samaBivyA", ("sam", "aBi", "vi", "A")),
    ("vipra", ("vi", "pra")), ("prapi", ("pra", "pi")), ("AsannI", None), ("vyaNgI", None), ("ekI", None),
])
def test_joined_prefixes_are_taken_apart(joined, parts):
    """A word with -I before kf or BU (AsannI, "near") is one word, however much it looks like A + ..."""
    assert prefixes.split_group(joined) == parts


@pytest.mark.parametrize(("lemma", "part", "klass", "split", "spelled"), [
    ("saMskf", "saMs", "8.P.", ("sam",), "saMkf"), ("parizkf", "pariz", "8.P.", ("pari",), "parikf"), ("upaskf", "upas", "6.P.", ("upa",), "upakf"),
    ("upaskf", "upas", "8.P.", ("upas",), "upaskf"), ("parIvf", "parI", "5.P.", ("pari",), "parivf"), ("SradDA", "Srad", "3.P.", ("Srat",), "SradDA"),
])
def test_the_s_before_kf_is_no_part_of_the_prefix(lemma, part, klass, split, spelled):
    from sanstok.dictionary.verbs import prefixes_of
    assert prefixes_of(Row("dcs", "1", lemma, "v", [], klass=klass, parts=(part, lemma[len(part):]))) == (split, spelled)


def test_ids_stay_with_their_words():
    """The noun that has come in is commoner, and still the pigeon keeps haritAla.n; an old id that leads elsewhere is not given again."""
    pigeon, orpiment, rare = _listed("", "haritAla", "n", ("a pigeon", 0)), _listed("", "haritAla", "n", ("orpiment", 9)), _listed("", "haritAla", "adj", ("yellow", 1))
    for word, ref in ((pigeon, "109017"), (orpiment, "2"), (rare, "3")):
        word.rows[0].ref, word.rows[0].count = ref, word.rows[0].senses[0].count
    merge.give_ids([orpiment, pigeon, rare], {"haritAla.adj"}, {"109017": "haritAla.n"})
    assert [w.id for w in (pigeon, orpiment, rare)] == ["haritAla.n", "haritAla.n.2", "haritAla.adj.2"]


@pytest.mark.parametrize(("en", "hi", "same"), [
    ("rice, husked grain", "चावल, साफ़ किया हुआ दाना", True), ("wealth", "धन", True), ("salutation", "प्रणाम", True), ("to prepare, to perfect", "तैयार करना", False),
])
def test_a_line_that_says_the_same_as_a_gloss(en, hi, same):
    ours = [RawSense("rice, grain of rice", hi="चावल (कच्चा)"), RawSense("wealth, riches", hi="धन, दौलत"), RawSense("greeting", hi="प्रणाम, नमस्ते")]
    assert bool(merge.says_the_same(RawSense(en, hi=hi), ours)) == same


def _word(pos: str, *senses: RawSense) -> merge.Word:
    word = merge.Word("x", pos)
    word.add(Row("glosses", "x", "x", pos, [s for s in senses if s.id]))
    word.add(Row("wiktionary", "x", "x", pos, [s for s in senses if not s.id]))
    merge.order_senses(word)
    return word


def test_a_source_that_repeats_our_meaning_adds_only_its_quotation():
    quoted = RawSense("to be agreeable to, please", src="wiktionary", examples=({"sa": "x"},))
    word = _word("v", RawSense("to please, to be liked", src="vaidya", id="x#1"), quoted)
    assert [s.en for s in word.senses] == ["to please, to be liked"]
    assert word.senses[0].examples


def test_a_new_meaning_is_added_after_ours():
    word = _word("n", RawSense("sun", src="dcs", id="x#1"), RawSense("a kind of plant", src="wiktionary"))
    assert [s.en for s in word.senses] == ["sun", "a kind of plant"]


def test_our_own_senses_are_never_folded_together():
    word = _word("adj", RawSense("short, small", src="dcs", id="x#1"), RawSense("short (of a vowel)", src="dcs", id="x#2"))
    assert len(word.senses) == 2


def test_every_alias_has_a_reason():
    lines = [line for line in files("sanstok.dictionary").joinpath("aliases.tsv").read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]
    assert lines
    for line in lines:
        asked, ours, why = line.split("\t")
        assert asked != ours and len(why) > 20


def test_accents_go_but_the_stroke_of_sh_stays():
    from sanstok.dictionary.sources.wiktionary import _plain_iast
    assert _plain_iast("vi\u015bv\u0101\u0301") == "viSvA"
    assert _plain_iast("daśamī́") == "daSamI"
    assert _plain_iast("mahatī́") == "mahatI"
    assert _plain_iast("ásura") == "asura"


def test_a_word_known_only_to_our_own_list_becomes_an_entry():
    from sanstok.dictionary import merge
    from sanstok.dictionary.records import RawSense, Row
    row = Row("glosses", "manuzyatva.n", "manuzyatva", "n", [RawSense("humanity", src="glosses")], genders=("n",))
    row.id = "manuzyatva.n"
    [word] = merge.nominals([row], {})
    merge.give_ids([word])
    assert word.id == "manuzyatva.n" and word.core is row


def test_no_and_on_are_words_in_our_files(tmp_path):
    from sanstok.dictionary.sources import glosses
    (tmp_path / "x.yaml").write_text("entries:\n- id: no.ind\n  lemma: no\n  pos: ind\n  senses:\n  - {id: 'no.ind#1', en: not, hi: नहीं, reviewed: false}\n",
                                     encoding="utf-8")
    [row] = glosses.rows(tmp_path)
    assert row.lemma == "no" and row.senses[0].reviewed is False


def test_build_and_fetch_stay_functions_after_their_files_are_imported():
    """A file called build.py would take the name of the function as soon as somebody imports it."""
    from importlib import import_module
    from sanstok import dictionary
    for name in ("building", "fetching", "search", "lookup"):
        import_module(f"sanstok.dictionary.{name}")
    assert all(callable(getattr(dictionary, name)) for name in dictionary.__all__)


def test_a_scrap_of_sanskrit_is_no_meaning():
    from sanstok.dictionary.merge import is_scrap
    english = {"grass", "without", "of", "metrical", "foot"}
    assert is_scrap("ṣaṇṇāṃ sādhikārāṇāṃ rājaputrāṇāṃ bhinnam āśramasthānam", english)
    assert is_scrap("(alchemy) grās karnā", english)
    assert is_scrap("nīla-dūrvā", english)
    for kept in ("Kuśa grass", "without Rāma", "Brahmā, Viṣṇu, Śiva", "(mineral) = rājāvarta", "māyā", "a tree", "practizing prāṇāyāma", "पाद (pāda, “metrical foot”)"):
        assert not is_scrap(kept, english), kept


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "a.txt").write_text(
        "# a comment\n\nsUta.n|सारथि, रथ हाँकने वाला|charioteer|classical|vaidya|790\nsUta.n|भाट|bard, teller of old stories|classical|dcs\n"
        "nobody.n|कोई नहीं|nobody|classical|dcs\nsUta.n|टूटी पंक्ति\njala.n|पानी|water|classical|dcs||नोट|a note\ngopAy.v10|बचाना|to protect|classical|dcs\n",
        encoding="utf-8")
    return tmp_path


def _listed(i, lemma, pos, *senses, src="dcs"):
    from sanstok.dictionary.merge import Word
    from sanstok.dictionary.records import RawSense, Row
    w = Word(lemma, pos, id=i)
    w.add(Row(src, "1", lemma, pos, [RawSense(en, src=src, count=n) for en, n in senses], id=i if src == "glosses" else ""))
    return w


def test_lines_of_meanings_open_their_entries(folder):
    from sanstok.dictionary.building import _add_meanings
    suta = _listed("sUta.n", "sUta", "n", ("carpenter", 90), ("charioteer", 50), ("quicksilver", 3))
    jala = _listed("jala.n", "jala", "n", ("water", 5), src="glosses")
    gup = _listed("gup.v1", "gup", "v", ("to guard", 5))
    report = _add_meanings([suta, jala, gup], folder)
    assert [s.en for s in suta.senses] == ["charioteer", "bard, teller of old stories", "carpenter", "quicksilver"]
    first = suta.senses[0]
    assert (first.id, first.hi, first.hi_by, first.reviewed, first.src, first.where) == \
        ("sUta.n#1", "सारथि, रथ हाँकने वाला", "sanstok", False, "vaidya", "p. 790")
    assert gup.senses[0].hi == "बचाना", "an old id leads to the entry that has taken its place"
    assert (report["lines"], report["used"], report["words"]) == (6, 3, 2)
    assert [(x["line"], x["id"]) for x in report["not_used"]] == [(5, "nobody.n"), (6, "sUta.n")]
    assert [(x["line"], x["id"]) for x in report["said_already"]] == [(7, "jala.n")]
    assert all(x["why"] and x["file"] == "a.txt" for x in (*report["not_used"], *report["said_already"]))


def test_a_line_for_a_word_of_our_own_list_comes_after_its_glosses(tmp_path):
    from sanstok.dictionary.building import _add_meanings
    (tmp_path / "a.txt").write_text("jala.n|पानी|water|classical|dcs\njala.n|जड़, मूर्ख|dull, stupid|classical|dcs\n", encoding="utf-8")
    jala = _listed("jala.n", "jala", "n", ("water", 5), src="glosses")
    report = _add_meanings([jala], tmp_path)
    assert [(s.en, s.id) for s in jala.senses] == [("water", ""), ("dull, stupid", "jala.n#2")]
    assert (report["used"], len(report["said_already"]), report["not_used"]) == (1, 1, [])


def test_no_folder_of_meanings_is_fine(tmp_path):
    from sanstok.dictionary.building import _add_meanings
    report = _add_meanings([], tmp_path / "none")
    assert (report["files"], report["lines"], report["used"], report["words"], report["not_used"]) == (0, 0, 0, 0, [])


def test_our_meanings_weigh_as_much_as_our_glosses(folder):
    from sanstok.dictionary import terms
    from sanstok.dictionary.building import _add_meanings
    word = _listed("sUta.n", "sUta", "n", ("carpenter", 90))
    before = terms.english(word, [], {})
    word.senses = word.rows[0].senses
    _add_meanings([word], folder)
    table = terms.english(word, [], {})
    assert table["charioteer"] == 1.0 and table["carpenter"] < 0.62 and "charioteer" not in before
    assert terms.hindi(word.senses)["सारथि"] == 1.0

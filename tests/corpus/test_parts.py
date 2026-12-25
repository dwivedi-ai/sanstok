"""The pieces: spelling, tags, joins, metre. Expected values come from the texts and tables named beside them.

Not covered: Vedic verb classes beyond the few shown, and metres other than anushtubh and the repeating ones.
"""

import io
import zipfile

import pytest

from sanstok.contracts import VerbSpec
from sanstok.corpus import align, conllu, make, metre, roots
from sanstok.corpus.spelling import a_stem, key
from sanstok.corpus.tags import features
from sanstok.corpus.translit import to_slp1


@pytest.mark.parametrize(("iast", "slp1"), [
    ("saṃskṛtoktiṣu", "saMskftoktizu"), ("kḷptam", "kxptam"), ("agnim īḷe", "agnim ILe"),
    ("k\uffb1ptyai", "kxptyE"), ("'yaṃ", "'yaM"), ("aiṣuḥ", "EzuH"), ("jhaṣa", "Jaza"),
])
def test_dcs_spelling_to_slp1(iast, slp1):
    assert to_slp1(iast) == slp1


# Tags and forms copied from DCS chapters; meanings from docs/research_notes/How to write correct Sanskrit/04, 05.
@pytest.mark.parametrize(("tag", "form", "expected"), [
    ("Tense=Pres|Mood=Ind|Person=3|Number=Sing", "gacCati", {"lakara": "lat", "voice": "active", "person": 3}),
    ("Tense=Impf|Mood=Ind|Person=3|Number=Sing", "agacCat", {"lakara": "lan"}),
    ("Tense=Past|Mood=Ind|Person=3|Number=Sing", "uvAca", {"lakara": "lit"}),
    ("Tense=Past|Mood=Ind|Formation=them|Person=3|Number=Sing", "agamat", {"lakara": "lun"}),
    ("Tense=Past|Mood=Ind|Formation=peri|Person=3|Number=Sing", "avalokayAmAsa", {"lakara": "lit"}),
    ("Tense=Fut|Mood=Ind|Formation=peri|Person=3|Number=Sing", "BavitA", {"lakara": "lut"}),
    ("Tense=Fut|Mood=Ind|Person=3|Number=Sing", "gamizyati", {"lakara": "lrt"}),
    ("Tense=Fut|Mood=Cond|Person=3|Number=Sing", "aBavizyat", {"lakara": "lrn"}),
    ("Tense=Past|Mood=Prec|Person=3|Number=Sing", "BUyAt", {"lakara": "ashirlin"}),
    ("Tense=Past|Mood=Jus|Person=2|Number=Sing", "kfTAH", {"lakara": "lun"}),
    ("Tense=Pres|Mood=Imp|Voice=Pass|Person=3|Number=Sing", "nirUpyatAm", {"lakara": "lot", "voice": "passive"}),
    ("Tense=Pres|Mood=Sub|Person=3|Number=Sing", "BavAti", {"lakara": None}),
    ("Mood=Ind|Number=Sing|Person=3|Tense=Past", "aByagamat", {"lakara": None}),
    ("Case=Nom|Gender=Masc|Number=Sing|VerbForm=Part", "gataH", {"krt": "ta", "case": 1, "gender": "m"}),
    ("Case=Nom|Gender=Masc|Number=Sing|VerbForm=Part", "uktavAn", {"krt": "tavat"}),
    ("Case=Nom|Gender=Masc|Number=Sing|Tense=Pres|VerbForm=Part", "jAnan", {"krt": "at"}),
    ("Case=Acc|Gender=Masc|Number=Sing|Tense=Pres|VerbForm=Part", "SayAnam", {"krt": "ana"}),
    ("Case=Nom|Gender=Masc|Number=Sing|Tense=Pres|VerbForm=Part|Voice=Pass", "rakzyamARaH", {"krt": "ya_passive"}),
    ("Case=Nom|Gender=Masc|Number=Sing|Tense=Pres|VerbForm=Part", "manyamAnaH", {"krt": "ana"}),
    ("Case=Nom|Gender=Masc|Number=Sing|Tense=Past|VerbForm=Part", "vidvAn", {"krt": None}),
    ("Case=Nom|Gender=Masc|Number=Sing|Tense=Fut|VerbForm=Part", "karizyan", {"krt": "syat"}),
    ("Case=Nom|Gender=Neut|Number=Sing|VerbForm=Gdv", "Bavitavyam", {"krt": "tavya"}),
    ("Case=Nom|Gender=Neut|Number=Sing|VerbForm=Gdv", "kAryam", {"krt": "ya_gerundive"}),
    ("Case=Nom|Gender=Masc|Number=Sing|VerbForm=Part", "dfzwavAn", {"krt": "tavat"}),
    ("Case=Nom|Gender=Masc|Number=Sing|VerbForm=Part", "labDavAn", {"krt": "tavat"}),
    ("Tense=Past|Mood=Ind|Voice=Pass|Person=3|Number=Sing", "akAri", {"lakara": "lun", "voice": "passive"}),
    ("VerbForm=Conv", "BUtvA", {"krt": "tva"}),
    ("VerbForm=Conv", "AdAya", {"krt": "ya_absolutive"}),
    ("VerbForm=Conv", "kAram", {"krt": None}),
    ("VerbForm=Inf", "drazwum", {"krt": "tum"}),
])
def test_verb_tags(tag, form, expected):
    found = features("VERB", tag, form)
    assert {name: getattr(found, name) for name in expected} == expected
    assert found.pada is None                      # DCS never says


def test_repeated_errors_of_dcs_are_put_right():
    """asina: 7.2.83, note 05. No aorist of bru: 2.4.53, note 04. Five to nineteen are always plural: note 08."""
    sitting = features("VERB", "Case=Nom|Gender=Masc|Number=Sing|VerbForm=Part", "AsInaH", "As")
    said = features("VERB", "Tense=Past|Mood=Ind|Formation=them|Person=1|Number=Sing", "abravam", "brU")
    six = features("NUM", "Case=Nom|Gender=Masc|Number=Sing", "zaw", "zaz")
    one, twenty = (features("NUM", "Case=Nom|Gender=Fem|Number=Sing", w, w) for w in ("eka", "viMSati"))
    assert (sitting.krt, said.lakara, six.number, one.number, twenty.number) == ("ana", "lan", 3, 1, 1)


def test_a_compound_member_has_no_case():
    assert features("NOUN", "Case=Cpd", "taRqula").model_dump(exclude_defaults=True) == {"pos": "n"}


# Hitopadesa and Mahabharata lines in DCS: printed letters, and the forms DCS lists for them.
@pytest.mark.parametrize(("printed", "listed", "forms"), [
    ("jAhnavIPenaleKeva", ["jAhnavI", "Pena", "leKA", "iva"], ["jAhnavI", "Pena", "leKA", "iva"]),
    ("saMskftoktizu", ["saMskfta", "uktizu"], ["saMskfta", "uktizu"]),
    ("prAyeRAnena", ["prAyeRa", "anena"], ["prAyeRa", "anena"]),
    ("sEva", ["sA", "eva"], ["sA", "eva"]),
    ("tacCrutvA", ["tat", "SrutvA"], ["tat", "SrutvA"]),
    ("cAsmAkaM", ["ca", "naH"], ["ca", "asmAkam"]),
    ("tavEva", ["te", "eva"], ["tava", "eva"]),
])
def test_forms_are_checked_against_print(printed, listed, forms):
    fitted = align.fit(printed, [align.choices(form, "", "") for form in listed])
    assert fitted.forms == forms
    assert fitted.spans[0][0] == 0 and fitted.spans[-1][1] == len(printed)


def test_places_overlap_only_where_letters_melted():
    """vadhu-vadana keeps every letter; na-aham shares its long a."""
    assert align.fit("vaDUvadana", [["vaDU"], ["vadana"]]).spans == [(0, 4), (4, 10)]
    assert align.fit("nAham", [["na"], ["aham"]]).spans == [(0, 2), (1, 5)]


def test_a_form_the_print_contradicts_is_refused():
    assert align.fit("tajjalam", [["sTalam"]]) is None


@pytest.mark.parametrize(("printed", "listed", "lemma", "tag", "form"), [
    ("BArata", "BAratEH", "BArata", "Case=Voc|Gender=Masc|Number=Sing", "BArata"),
    ("BagavAn", "Bagavant", "Bagavant", "Case=Nom|Gender=Masc|Number=Sing", "BagavAn"),
    ("Bagavato", "BagavantaH", "Bagavant", "Case=Gen|Gender=Masc|Number=Sing", "BagavataH"),
    ("tattvataH", "tattvAt", "tattva", "Case=Abl|Gender=Neut|Number=Sing", "tattvataH"),
    ("vana", "vane", "vana", "Case=Loc|Gender=Neut|Number=Sing", "vane"),
    ("ravir", "raviH", "ravi", "Case=Nom|Gender=Masc|Number=Sing", "raviH"),
    ("nfRAM", "nFRAm", "nf", "Case=Gen|Gender=Masc|Number=Plur", "nfRAm"),
    ("asminn", "asmin", "idam", "Case=Loc|Gender=Masc|Number=Sing", "asmin"),
])
def test_wrong_program_forms_are_replaced_by_the_printed_one(printed, listed, lemma, tag, form):
    word = conllu.RawWord(printed, listed, 1, lemma, "NOUN", tag, "")
    assert make._free_form(word)[0] == form


def test_words_missing_from_the_analysis_and_damaged_letters_are_noticed():
    rows = """## text: Kirātārjunīya
## chapter: Kir, 9
## chapter_id: 9694
# text = yadi neṣṭātmanaḥ pīḍā
# sent_id = 1
# sent_counter = 1
# sent_subcounter = 1
1\tyadi\tyadi\tSCONJ\t_\t\t_\t_\t_\tLemmaId=1|OccId=1|Unsandhied=yadi
2\tpīḍā\tpīḍā\tNOUN\t_\tCase=Nom|Gender=Fem|Number=Sing\t_\t_\t_\tLemmaId=2|OccId=2|Unsandhied=pīḍā

# text = [... au3 Zeichenjh] yadi
# sent_id = 2
1\tyadi\tyadi\tSCONJ\t_\t\t_\t_\t_\tLemmaId=1|OccId=1|Unsandhied=yadi
"""
    first, second = conllu.parse(io.StringIO(rows)).lines
    places, flaws = make._place(first)
    assert (places, flaws) == ([0, len("yadi nezwAtmanaH ")], make.GAP)
    assert make._place(second)[1] & make.DAMAGED


def test_an_empty_chapter_file_is_left_out(tmp_path):
    with zipfile.ZipFile(tmp_path / "x.zip", "w") as archive:
        archive.writestr("files/A/A-0000-A, 1-1.conllu", "## text: A\n## chapter: A, 1\n## chapter_id: 1\n")
        archive.writestr("files/A/A-0001-A, 2", "")
        assert [chapter.name for chapter in conllu.read(archive)] == ["A, 1"]


def test_metre_finds_verse_inside_prose():
    prose = ["tataH sa brAhmaRo gfhaM gatvA BAryAm uvAca", "sA brUte kim etat", "kiM ca"]
    verse = ["udyamena hi siDyanti kAryARi na manoraTEH", "na hi suptasya siMhasya praviSanti muKe mfgAH"]
    assert metre.verse_lines(prose + verse + prose) == [False] * 3 + [True] * 2 + [False] * 3
    assert metre.weights("udyamena hi siDyanti") == "GLGLLGGL"


def test_spelling_keys_join_habits_but_not_words():
    assert key("saNgama", "n") == key("saMgama", "n")
    assert key("tatas", "ind") == key("tataH", "ind")
    assert key("mahant", "adj") == key("mahat", "adj")
    assert key("asmad", "pron") == key("mad", "pron") and key("kim", "pron") == key("ka", "pron")
    assert key("cet", "ind") == key("ced", "ind") and key("kvacit", "ind") == key("kvacid", "ind")
    assert key("pattra", "n") == key("patra", "n") and key("vArttA", "n") == key("vArtA", "n")
    assert key("manas", "n") != key("manA", "n")
    assert key("danta", "n") != key("data", "n")


@pytest.mark.parametrize(("spec", "dcs"), [
    (VerbSpec(root="gam", gana=1, prefixes=["A"]), "Agam"),
    (VerbSpec(root="gam", gana=1, prefixes=["sam", "A"]), "samAgam"),
    (VerbSpec(root="nam", gana=1, prefixes=["pra"]), "praRam"),
    (VerbSpec(root="sad", gana=1, prefixes=["ni"]), "nizad"),
    (VerbSpec(root="sTA", gana=1, prefixes=["ud"]), "utTA"),
    (VerbSpec(root="tF", gana=1, prefixes=["ud"]), "uttf"),
    (VerbSpec(root="cint", gana=10), "cintay"),
    (VerbSpec(root="cur", gana=10), "coray"),
    (VerbSpec(root="BU", gana=1, derived="causative"), "BAvay"),
    (VerbSpec(root="sTA", gana=1, derived="causative"), "sTApay"),
    (VerbSpec(root="kf", gana=8, derived="causative"), "kAray"),
    (VerbSpec(root="kf", gana=8, prefixes=["sam"]), "saMskf"),
    (VerbSpec(root="kf", gana=8, prefixes=["pari"]), "parizkf"),
    (VerbSpec(root="ay", gana=1, prefixes=["parA"]), "palAy"),
    (VerbSpec(root="i", gana=2, prefixes=["aDi"], derived="causative"), "aDyApay"),
])
def test_our_verbs_are_found_under_dcs_spellings(spec, dcs):
    assert dcs in roots.spellings(spec)


@pytest.mark.parametrize("form", ["gata", "gataH", "gatA", "gatam", "gatena", "gatAyAH", "gatAnAm", "gateByaH", "gatezu"])
def test_stem_of_a_participle(form):
    assert a_stem(form) == "gata"

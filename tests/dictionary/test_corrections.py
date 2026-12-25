"""Faults that a tester found by comparing the dictionary with the corpus and by clicking the words of the lessons (24 December 2026)."""

import json
import re
from collections import Counter
from importlib.resources import files

import pytest
import yaml

from sanstok import dictionary
from sanstok.dictionary import genders, keys, merge
from sanstok.dictionary.merge import Word
from sanstok.dictionary.records import RawSense, Row
from sanstok.dictionary.sources import left_out
from sanstok.dictionary.sources.names import in_print
from sanstok.paths import content_dir


@pytest.fixture(scope="module")
def bodies(db):
    return {i: json.loads(raw) for table in ("entry", "vaidya_entry") for i, raw in db.execute(f"SELECT id, body FROM {table}")}


# ---------------------------------------------------------------- genders

@pytest.mark.parametrize(("entry_id", "expected"), [
    *((f"{w}.n", ["m"]) for w in "kratu manyu vanaspati Uru kukzi sUta nala BAskara pannaga BAradvAja agastya uraga muni".split()),
    *((f"{w}.n", ["f"]) for w in "kadalI piqakA yajyA codanA kanDarA kOkilI vArttAkI vaRijyA garhaRA avakA nikumBilA".split() if w != "kOkilI"),
    ("astra.n", ["n", "m"]), ("yoni.n", ["f", "m"]), ("vrata.n", ["n", "m"]), ("maDya.n", ["n", "m"]), ("jAnu.n", ["n", "m"]),
])
def test_genders_follow_the_texts(entry_id, expected):
    assert dictionary.get(entry_id).nominal.genders == expected


@pytest.mark.parametrize(("old", "new"), [("piqaka.n", "piqakA.n"), ("yajya.n", "yajyA.n"), ("kanDara.n", "kanDarA.n"), ("kadala.n", "kadalI.n"), ("muni.name", "muni.n")])
def test_the_old_id_opens_the_feminine(old, new):
    assert dictionary.get(old).id == new


def _noun(ref, lemma, listed):
    word = Word(lemma, "n", senses=[RawSense("x")])
    word.add(Row("dcs", ref, lemma, "n", [RawSense("x")], genders=listed))
    return word


def test_rare_genders_go_unless_vaidya_prints_both(monkeypatch):
    used = {"1": Counter(m=100, n=2), "2": Counter(m=100, n=2), "3": Counter(m=10, n=30), "4": Counter(m=1, n=3)}
    monkeypatch.setattr(genders, "counts", lambda: (used, used))
    words = [_noun("1", "kratu", ("n", "m")), _noun("2", "daRqa", ("m", "n")), _noun("3", "astra", ("m", "n")), _noun("4", "vraRa", ("m", "n"))]
    genders.order(words, {keys.fold("daRqa"): {"m", "n"}})
    assert [w.genders for w in words] == [["m"], ["m", "n"], ["n", "m"], ["m", "n"]]


# ---------------------------------------------------------------- synonyms

@pytest.mark.parametrize(("one", "others"), [
    ("namas.n", "Bojana KAdana"), ("idAnIm.ind", "tu aTa tatra"), ("aDunA.ind", "tu aTa tatra"), ("tadA.ind", "tu aTa"), ("tatas.ind", "tu aTa"),
    ("na.ind", "iva"), ("nu.ind", "idAnIm"), ("SiSna.n", "pucCa lANgUla"), ("sadA.ind", "sarvatra"), ("vana.n", "vfkza raSmi"), ("ganDarva.n", "aSva"), ("vft.v1", "cezw"), ("A-laB.v1", "hu yaj"),
])
def test_no_false_synonyms(one, others):
    near = {i.split(".")[0] for i in dictionary.get(one).synonyms}
    assert not near & set(others.split())


def test_true_synonyms_are_still_there():
    for one, other in (("aSva.n", "haya.n"), ("jala.n", "vAri.n"), ("idAnIm.ind", "aDunA.ind"), ("hastin.n", "gaja.n")):
        assert other in dictionary.get(one).synonyms, (one, dictionary.get(one).synonyms)


# ---------------------------------------------------------------- words nobody should learn here

def test_no_abusive_hindi(bodies):
    assert [(i, s["hi"]) for i, b in bodies.items() for s in b["senses"] if left_out.abusive(s.get("hi", ""), "hi")] == []


def test_no_abusive_english_from_translations(bodies):
    bad = [(i, s["en"]) for i, b in bodies.items() for s in b["senses"] if "translations of" in s.get("where", "") and left_out.abusive(s["en"] + " " + s["where"], "en")]
    assert bad == []


def test_both_spellings_of_a_letter_are_found():
    assert left_out.abusive("लिंग, लौड़ा", "hi") and left_out.abusive("लिंग, लौ\u095cा", "hi")


def test_vaidyas_nouns_do_not_turn_into_names():
    """preraRA is "urging on" in Vaidya and a name in our list; both can be opened."""
    for word in ("preraRA", "cinmaya", "dAminI", "kuladIpa"):
        name = dictionary.get(f"{word}.name")
        assert dictionary.get(f"{word}.n").senses[0].en and [s.source.id for s in name.senses] == ["indian_names"], word


def test_plain_names_of_parts_of_the_body_stay():
    assert "गुदा" in dictionary.get("guda.n").senses[0].hi and "नितंब" in dictionary.get("jaGana.n").senses[0].hi
    assert dictionary.get("SiSna.n").senses[0].hi == "शिश्न, लिंग"


# ---------------------------------------------------------------- meanings

@pytest.mark.parametrize(("entry_id", "language", "wrong"), [
    ("nava.adj", "en", "nine"), ("anta.n", "en", "inside"), ("vI.v2", "hi", "जनजाति"), ("pat.v1", "hi", "अमानवी"), ("pat.v1", "en", "cut off"),
    ("lakzmI.name", "hi", "मोह"), ("aDi-i.v2", "en", "copulate"),
])
def test_wrong_meanings_are_gone(entry_id, language, wrong):
    assert not any(wrong in getattr(s, language) for s in dictionary.get(entry_id).senses)


def test_hindi_for_many_meanings_is_not_given_to_one():
    """vI: "to go, to pervade, to surround ..." has one Hindi list; it stood beside "to go" alone."""
    assert not any("फेंकना" in s.hi and "throw" not in s.en for s in dictionary.get("vI.v2").senses)


def test_everyday_meanings_come_before_those_of_the_medical_texts():
    for entry_id, word in (("vAyu.n", "fart"), ("suKa.n", "sexual"), ("vastu.n", "penis")):
        assert not any(word in s.en for s in dictionary.get(entry_id).senses[:4]), entry_id


# ---------------------------------------------------------------- duplicates, spelling

@pytest.mark.parametrize(("typed", "entry_id"), [
    ("uB.adj", "uBa.num"), ("ced.ind", "cet.ind"), ("kadAcid.ind", "kadAcit.ind"), ("kvacid.ind", "kvacit.ind"), ("samantataH.ind", "samantatas.ind"),
    ("niH.ind", "nis.ind"), ("pra-A-dus-BU.v1", "prAdus-BU.v1"),
])
def test_one_entry_for_one_word(typed, entry_id):
    assert dictionary.get(typed).id == entry_id
    if typed not in ("uB.adj", "pra-A-dus-BU.v1"):              # uB is also a root
        assert entry_id in [e.id for e in dictionary.by_lemma(typed.split(".")[0])]


def test_no_indeclinable_is_written_as_before_another_word(db):
    assert [i for i, in db.execute("SELECT id FROM entry WHERE pos = 'ind' AND (lemma LIKE '%cid' OR lemma LIKE '%ced') AND lemma NOT IN ('id')")] == []
    assert merge._usual_end("samantataH") == "samantatas" and merge._usual_end("punaH") == "punaH" and merge._usual_end("saced") == "sacet"


# ---------------------------------------------------------------- words of the lessons

@pytest.mark.parametrize(("typed", "entry_id"), [
    ("अध्यापिका", "aDyApikA.n"), ("अत्युत्तम", "atyuttama.adj"), ("दिल्ली", "dillI.name"), ("मीरा", "mIrA.name"), ("कवयित्री", "kavayitrI.n"),
    ("सुन्दरता", "sundara.adj"), ("नूतना", "nUtana.adj"), ("विशालतर", "viSAla.adj"), ("शिक्षिका", "SikzikA.n"), ("छात्रा", "CAtrA.n"),
    ("dilli", "dillI.name"), ("viśālatara", "viSAla.adj"),
])
def test_search_opens_the_words_of_the_lessons(typed, entry_id):
    assert dictionary.search(typed).hits[0].entry.id == entry_id


def test_a_name_typed_without_marks_is_among_the_first():
    assert "mIrA.name" in [h.entry.id for h in dictionary.search("mira").hits[:3]]


@pytest.mark.parametrize(("form", "entry_id", "lemma", "place"), [
    ("aDyApikAyAH", "aDyApikA.n", "aDyApikA", ("f", 6, 1, "")), ("dillyAm", "dillI.name", "dillI", ("f", 7, 1, "")), ("mIrA", "mIrA.name", "mIrA", ("f", 1, 1, "")),
    ("atyuttamam", "atyuttama.adj", "atyuttama", ("n", 1, 1, "")), ("sundaratA", "sundara.adj", "sundaratA", ("f", 1, 1, "")),
    ("sundaratAyAH", "sundara.adj", "sundaratA", ("f", 6, 1, "")), ("sundaratvena", "sundara.adj", "sundaratva", ("n", 3, 1, "")),
    ("nUtanAm", "nUtana.adj", "nUtana", ("f", 2, 1, "")), ("viSAlataraH", "viSAla.adj", "viSAlatara", ("m", 1, 1, "comparative")),
    ("viSAlatareRa", "viSAla.adj", "viSAlatara", ("n", 3, 1, "comparative")), ("sundaratamA", "sundara.adj", "sundaratama", ("f", 1, 1, "superlative")),
])
def test_forms_of_the_words_of_the_lessons(form, entry_id, lemma, place):
    found = dictionary.lookup_form(form)
    assert (entry_id, lemma, place) in {(a.entry_id, a.lemma.slp1, (a.features.gender, a.features.case, a.features.number, a.features.degree)) for a in found}


@pytest.mark.parametrize("word", ["tA", "tvam", "devA", "xyztA", "rAmatara", "kaTamaya"])
def test_the_grammar_is_not_stretched(word):
    """An unknown base, a name compared, or a bare suffix make no word."""
    assert not any(a.lemma.slp1.endswith(("tA", "tva", "tara", "tama")) and a.score == 0.3 for a in dictionary.lookup_form(word))


def test_a_word_with_its_own_entry_keeps_it():
    assert {a.entry_id for a in dictionary.lookup_form("kavitvam")} == {"kavitva.n"}
    assert dictionary.search("महत्ता").hits[0].entry.id == "mahattA.n"


def test_every_name_of_our_list_opens_something(db):
    names = [n for path in (content_dir() / "names").glob("*.yaml") for rows in yaml.safe_load(path.read_text(encoding="utf-8")).values() for n in " ".join(rows).split()]
    from sanstok.text import to_slp1
    without = [n for n in names if not dictionary.by_lemma(to_slp1(n)) and not dictionary.lookup_form(to_slp1(n))]
    assert len(names) > 500 and without == []


def test_names_in_print():
    assert [in_print(s) for s in ("mIrA", "Sarman", "dvivedin", "citrA")] == ["Mira", "Sharma", "Dvivedi", "Chitra"]


def test_everyday_words_rank_as_such():
    """The old texts do not have SikzikA and CAtrA. Their count says so; their rank is that of the words a beginner needs."""
    for entry_id in ("SikzikA.n", "CAtrA.n", "aDyApikA.n"):
        entry = dictionary.get(entry_id)
        assert entry.level == 1 and entry.count == 0 and entry.rank <= 1000


def test_the_list_of_what_is_left_out_gives_reasons():
    rows = [line.split("\t") for line in files("sanstok.dictionary.sources").joinpath("left_out.tsv").read_text(encoding="utf-8").splitlines() if line[0] != "#"]
    assert all(len(r) == 4 and all(r) for r in rows)
    assert left_out.abusive("ab, गांड", "hi") and not left_out.abusive("बुरा सपना", "hi") and not re.search("गुदा|लिंग|योनि", " ".join(r[2] for r in rows))

"""Entries: ids, what the form engine needs, order of senses, Hindi, and the sources that every meaning must name."""

import json
import threading
import time
from importlib.resources import files

import pytest
import yaml

from sanstok import dictionary, paths
from sanstok.dictionary.store import has_vaidya, tables
from sanstok.text import normalize


def _core() -> list[dict]:
    out = []
    for path in sorted((paths.content_dir() / "glosses").glob("*.yaml")):
        found = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        out += found.get("entries", []) if isinstance(found, dict) else found
    return out


def test_ids_are_unique_and_follow_the_rule(db):
    bad = db.execute("SELECT id FROM entry WHERE id NOT GLOB '*.n*' AND id NOT GLOB '*.adj*' AND id NOT GLOB '*.v[0-9]*' AND id NOT GLOB '*.ind*' "
                     "AND id NOT GLOB '*.pron*' AND id NOT GLOB '*.num*' AND id NOT GLOB '*.prefix*'").fetchall()
    assert bad == []
    assert db.execute("SELECT count(*) - count(DISTINCT id) FROM entry").fetchone() == (0,)


def test_our_own_entries_win():
    """Every word written by hand is there, with its meanings first and in its own order."""
    missing, wrong = [], []
    for given in _core():
        entry = dictionary.get(given["id"])
        if entry is None:
            missing.append(given["id"])
        elif [s.en for s in entry.senses[:len(given["senses"])]] != [s["en"] for s in given["senses"]]:
            wrong.append(given["id"])
    assert missing == []
    assert wrong == []


@pytest.mark.parametrize(("entry_id", "genders"), [("deva.n", ["m"]), ("nadI.n", ["f"]), ("Pala.n", ["n"]), ("mitra.n", ["n"]), ("sundara.adj", ["m", "f", "n"])])
def test_nominal_spec(entry_id, genders):
    assert dictionary.get(entry_id).nominal.genders == genders


@pytest.mark.parametrize(("entry_id", "root", "gana", "prefixes"), [
    ("gam.v1", "gam", 1, []), ("A-gam.v1", "gam", 1, ["A"]), ("dA.v3", "dA", 3, []), ("jYA.v9", "jYA", 9, []), ("kf.v8", "kf", 8, []), ("as.v2", "as", 2, []),
])
def test_verb_spec(entry_id, root, gana, prefixes):
    verb = dictionary.get(entry_id).verb
    assert (verb.root, verb.gana, verb.prefixes) == (root, gana, prefixes)
    assert verb.upadesha


def test_prefix_spellings_reach_the_same_word():
    for one, other in (("ut-pat.v1", "ud-pat.v1"), ("nir-gam.v1", "nis-gam.v1")):
        assert dictionary.get(one).id == dictionary.get(other).id


def test_homonyms_stay_apart():
    assert dictionary.get("vid.v2").verb.gana == 2
    assert dictionary.get("vid.v6").verb.gana == 6
    assert len({e.id for e in dictionary.by_lemma("vid", "v")}) >= 2


def test_every_meaning_names_a_known_source(db):
    known = {"glosses", "dcs", "wiktionary", "ashtadhyayi", "vaidya"}
    for table in tables("entry"):
        sources = {s for s, in db.execute(f"SELECT DISTINCT json_extract(value, '$.src') FROM {table}, json_each(body, '$.senses')")}
        assert sources and all(sources)
        if table == "vaidya_entry":
            assert sources <= known


def test_vaidya_stays_in_tables_of_its_own(db):
    """So that a build without GPL material is possible."""
    row = db.execute("SELECT count(*) FROM entry, json_each(body, '$.senses') WHERE json_extract(value, '$.src') = 'vaidya' AND json_extract(value, '$.id') IS NULL").fetchone()
    assert row == (0,)


def test_hindi_is_never_unmarked(db):
    row = db.execute("SELECT count(*) FROM entry, json_each(body, '$.senses') WHERE json_extract(value, '$.hi') > '' AND json_extract(value, '$.hi_by') IS NULL").fetchone()
    assert row == (0,)


def test_unknown_id():
    assert dictionary.get("nothing.n") is None
    assert dictionary.get("") is None
    assert dictionary.by_lemma("qqq") == []


def test_common_words():
    first = dictionary.common(level=1, limit=50)
    assert len(first) == 50
    assert all(e.level == 1 for e in first)


def test_speed():
    dictionary.warm()
    queries = ["water", "पानी", "गच्छति", "gacchati", "vidya", "to go", "beautifull", "सुंदर", "राम", "zzzz", "a", "the", "देवेषु"]
    for q in queries:
        dictionary.search(q)
    slowest = 0.0
    for q in queries:
        tries = []
        for _ in range(3):                                       # the best of three: a busy computer is not a slow search
            start = time.perf_counter()
            dictionary.search(q)
            tries.append(time.perf_counter() - start)
        slowest = max(slowest, min(tries))
    assert slowest < 0.05
    ids = [e.id for e in dictionary.common(limit=200)]
    start = time.perf_counter()
    for i in ids:
        dictionary.get(i)
    assert (time.perf_counter() - start) / len(ids) < 0.002


def test_several_threads():
    wrong: list[str] = []

    def work() -> None:
        for _ in range(10):
            if dictionary.search("water").hits[0].entry.id != "jala.n" or dictionary.get("gam.v1") is None:
                wrong.append("wrong answer")

    threads = [threading.Thread(target=work) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert wrong == []


def test_one_spelling_for_one_word(db):
    """saNkzepa and saMkzepa are one word: one entry, spelled as `text.normalize` spells it."""
    for table in tables("entry"):
        assert [r for r in db.execute(f"SELECT id, lemma FROM {table}") if normalize(r[0]) != r[0] or normalize(r[1]) != r[1]] == []
    for one, other in (("saNkzepa.n", "saMkzepa.n"), ("saNKyA.n", "saMKyA.n"), ("kiYcit.ind", "kiMcit.ind")):
        assert dictionary.get(one) is not None
        assert dictionary.get(one).id == dictionary.get(other).id == one
    assert dictionary.get("saMvAda.n").id == "saMvAda.n"
    assert [e.id for e in dictionary.by_lemma("saMkzepa")] == [e.id for e in dictionary.by_lemma("saNkzepa")] != []


@pytest.mark.parametrize(("one", "other"), [("संक्षेप", "सङ्क्षेप"), ("saṃkhyā", "saṅkhyā"), ("saMKyA", "saNKyA")])
def test_both_spellings_are_found(one, other):
    first, second = (dictionary.search(q).hits[0] for q in (one, other))
    assert first.entry.id == second.entry.id
    assert first.matched == second.matched == "lemma"


@pytest.mark.parametrize(("asked", "found"), [
    ("Sru.v5", "Sru.v1"), ("paS.v4", "dfS.v1"), ("gA.v4", "gE.v1"), ("DyA.v4", "DyE.v1"), ("ardDa.n", "arDa.n"), ("Siva.n", "Siva.name"),
])
def test_variant_ids_lead_to_the_entry(asked, found):
    assert dictionary.get(asked).id == found


def test_a_derived_verb_is_found_by_its_stem():
    verb = dictionary.get("cikIrz.v1").verb
    assert (verb.root, verb.gana, verb.derived) == ("kf", 8, "desiderative")


def test_alias_targets_exist():
    from sanstok.dictionary.store import aliases
    assert [ours for ours in aliases().values() if dictionary.get(ours) is None or dictionary.get(ours).id != ours] == []


def test_what_the_vocabulary_says_reaches_the_reader():
    """Notes, cases, neighbours and topics of every hand-written entry."""
    for given in _core():
        entry = dictionary.get(given["id"])
        assert entry.topics == given.get("topics", [])
        for sense, wanted in zip(entry.senses, given["senses"]):
            assert (sense.note is not None) == bool(wanted.get("note"))
            assert (sense.case_note is not None) == bool(wanted.get("cases"))
        assert {n.entry_id for n in entry.near} <= {n["id"] for n in given.get("near", [])}


def test_neighbours_exist():
    near = [n for e in dictionary.common(limit=2000) for n in e.near]
    assert len(near) >= 20
    assert [n.entry_id for n in near if dictionary.get(n.entry_id) is None] == []


def test_topics():
    topics = dictionary.topics()
    assert topics["nature"] > 50
    assert all("nature" in e.topics for e in dictionary.common(topic="nature", limit=30))
    assert dictionary.common(topic="nature", level=1, limit=5)


def _nominal(entry_id: str):
    return dictionary.get(entry_id).nominal


def test_gender_fits_the_ending():
    """DCS writes "mf" beside triPalA: masculine triPala, feminine triPalA. No noun in -A, -I is neuter; one in -a is feminine only by another stem."""
    assert _nominal("triPalA.n").genders == ["f"]
    assert _nominal("DArA.n").genders == ["f"]
    assert _nominal("gopA.n").genders == ["m"]


def test_no_impossible_gender_anywhere(db):
    wrong = []
    for table in tables("entry"):
        for entry_id, lemma, raw in db.execute(f"SELECT id, lemma, json_extract(body, '$.nominal') FROM {table} WHERE pos IN ('n', 'name')"):
            made = json.loads(raw) if raw else {"genders": []}
            if lemma[-1] in "AI" and "n" in made["genders"] or lemma[-1] == "a" and "f" in made["genders"] and not made.get("feminine"):
                wrong.append(entry_id)
    assert wrong == []


@pytest.mark.parametrize(("strong", "usual"), [("mahant.adj", "mahat.adj"), ("hanumant.n", "hanumat"), ("jagant.n", "jagat.n"), ("ahar.n", "ahan.n"), ("SreyaMs.adj", "Sreyas.adj")])
def test_strong_stems_are_the_same_word(strong, usual):
    assert dictionary.get(strong).id.startswith(usual)


def test_no_strong_stem_is_left(db):
    for table in tables("entry"):
        assert db.execute(f"SELECT id FROM {table} WHERE pos != 'v' AND (lemma GLOB '*?ant' OR lemma GLOB '*[yv]aMs' OR lemma = 'ahar')").fetchall() == []


def test_joint_of_a_compound_is_marked_in_the_stem_only(db):
    marked = [(i, l, s) for i, l, s in db.execute("SELECT id, lemma, json_extract(body, '$.nominal.stem') FROM entry WHERE pos NOT IN ('v', 'ind')") if s and "-" in s]
    assert len(marked) > 300
    assert all(s.replace("-", "") == l and "-" not in i for i, l, s in marked)


def test_every_nominal_spec_has_a_table(db):
    """The odd endings are where a table can be missing."""
    from sanstok.contracts import NominalSpec
    forms = pytest.importorskip("sanstok.forms")
    rows = db.execute("SELECT id, json_extract(body, '$.nominal') FROM entry WHERE json_extract(body, '$.nominal') IS NOT NULL AND "
                      "(substr(lemma, -1) NOT IN ('a','A','i','I','u','U','f','n','t','s','d') OR length(lemma) < 3)").fetchall()
    for entry_id, raw in rows:
        assert any(cell.forms for table in forms.decline(NominalSpec(**json.loads(raw))) for row in table.cells for cell in row), entry_id


def test_hindi_of_a_prefix_verb_stands_under_the_meaning_it_translates():
    """The root list says "to mock" for A-kzip; the commonest sense of the verb is another one."""
    first = dictionary.get("A-kzip.v6").senses[0]
    assert "उपहास" not in first.hi


def test_related_verb_is_the_one_that_means_the_same():
    """dAyaka "giving" can be made from five roots dA, dE, do; only "give" is meant."""
    related = dictionary.get("dAyaka.adj").related
    assert "dA.v3" in related
    assert not {"dA.v2", "dE.v1"} & set(related)


def test_labels_of_grammarians_are_not_words():
    assert dictionary.by_lemma("prIyati") == []
    assert all("[indecl" not in s.en for s in dictionary.get("uta.ind").senses)


def test_side_meanings_lend_no_synonyms():
    """pariRAma "change" is also used for digestion, and digestion is called fire."""
    assert not {"agni.n", "vahni.n"} & set(dictionary.get("pariRAma.n").synonyms)
    assert "muKa.n" not in dictionary.get("SikzA.n").synonyms
    assert "muKa.n" not in dictionary.get("upadeSa.n").synonyms, "muKa means teaching three times in the texts and mouth hundreds of times"
    assert {"gaja.n", "nAga.n"} & set(dictionary.get("hastin.n").synonyms)


def test_no_entry_opens_with_a_bare_cross_reference_if_it_has_a_meaning():
    from sanstok.dictionary import store
    rows = store.connection().execute("""select id from entry where json_extract(body, '$.senses[0].en') like '=%'
        and exists (select 1 from json_each(body, '$.senses') where json_extract(value, '$.en') not like '=%'
                    and coalesce(json_extract(value, '$.usage'), '') <> 'vedic')""").fetchall()
    assert rows == []


def test_frames_reach_the_verb():
    assert any(s.frames for s in dictionary.get("dA.v3").senses)
    assert any(s.frames for s in dictionary.get("gam.v1").senses)


def test_every_listed_verb_id_can_be_fetched():
    from sanstok.dictionary import store
    ids = [r[0] for r in store.connection().execute("select id from entry where pos = 'v'")]
    assert len(ids) > 10_000
    assert [i for i in ids if (e := dictionary.get(i)) is None or e.id != i] == []


@pytest.mark.parametrize("asked", ["hiM-kf.v8", "samalaM-kf.v8", "saMpuwI-kf.v8", "huM-kf.v8", "kiMpuruzI-kf.v8"])
def test_ids_with_anusvara(asked):
    assert dictionary.get(asked).verb.root == "kf"


@pytest.mark.parametrize("asked, root, prefixes", [("vi-rac.v10", "rac", ["vi"]), ("pari-gaR.v10", "gaR", ["pari"]), ("palAy.v1", "ay", ["parA"]),
                                                   ("tiras-DA.v3", "DA", ["tiras"]), ("ava-stamB.v9", "stamB", ["ava"]),
                                                   ("antar-DA.v3", "DA", ["antar"]), ("antar-gam.v1", "gam", ["antar"])])
def test_verbs_that_had_no_root(asked, root, prefixes):
    e = dictionary.get(asked)
    assert (e.verb.root, e.verb.prefixes) == (root, prefixes)


def test_ava_gf_is_class_six():
    assert dictionary.get("ava-gF.v9").id == "ava-gF.v6"


@pytest.mark.parametrize("form, meaning", [("gopAyati", "protect"), ("jugupsate", "detest"), ("cikitsati", "heal"), ("titikzate", "bear")])
def test_twin_roots_make_the_form_they_are_listed_under(form, meaning):
    """gup is two verbs: gopAyati "protects" and jugupsate "is disgusted"."""
    from sanstok import forms
    ids = {a.entry_id for a in dictionary.lookup_form(form) if a.entry_id}
    made = [e for i in ids if (e := dictionary.get(i)) and e.verb and form in {f.text.slp1 for f in forms.conjugate_cell(e.verb, "lat", 3, 1)}]
    assert any(meaning in s.en for e in made for s in e.senses), (ids, form)


def test_counts_come_from_the_whole_corpus():
    """DCS files these under a second number, under another part of speech, or without a meaning."""
    counts = {i: dictionary.get(i).count for i in ("gata.adj", "mukta.adj", "kim.pron", "cet.ind", "viMSati.num", "saptati.num", *(["yaTAsuKam.ind"] if has_vaidya() else []))}
    assert min(counts.values()) > 100, counts
    assert dictionary.get("kaT.v10").count > 1000
    assert dictionary.get("kf.v5").count < 100, "the uses of kf 'do' belong to class 8 alone"


def test_no_common_verb_with_a_known_root_lacks_it():
    """Above 200 uses only verbs made from nouns, and one Vedic root, have no root of the Dhatupatha."""
    from sanstok.dictionary import store
    rows = store.connection().execute("select id from entry where pos = 'v' and count > 200 and json_extract(body, '$.verb') is null")
    assert {r[0] for r in rows} <= {"mahIy.v10", "Ipsay.v10", "dIdI.v10"}


def test_every_word_of_our_own_list_is_an_entry():
    """Fails when content/glosses is newer than the database: build it again."""
    for path in sorted((paths.content_dir() / "glosses").glob("*.yaml")):
        for item in yaml.safe_load(path.read_text(encoding="utf-8")).get("entries") or ():
            entry = dictionary.get(item["id"])
            assert entry, f"{item['id']} of {path.name} is not in the database"


def test_feminine_of_pronouns():
    """tasyAH comes from tad itself; a stem tA would give a wrong form."""
    for i in ("tad", "etad", "yad", "kim", "idam", "adas"):
        assert not dictionary.get(f"{i}.pron").nominal.feminine
    assert dictionary.get("viSva.pron").nominal.feminine == "viSvA"


def test_feminines_keep_their_consonants():
    """Accents of the source were once cut together with the stroke of S: daSama had dasamI."""
    from sanstok.dictionary import store
    rows = store.connection().execute(
        "select id, json_extract(body, '$.nominal.stem'), json_extract(body, '$.nominal.feminine') f from entry where f is not null").fetchall()
    assert len(rows) > 1000
    assert [r for r in rows if "S" in r[1] and "S" not in r[2]] == []


def _course_words():
    lessons = yaml.safe_load((paths.content_dir() / "lessons" / "syllabus.yaml").read_text(encoding="utf-8"))["lessons"]
    return list(dict.fromkeys(w for lesson in (lessons.values() if isinstance(lessons, dict) else lessons) for w in lesson.get("words", ())))


def test_every_word_of_the_course_opens_with_a_hindi_meaning():
    words = _course_words()
    assert len(words) > 700
    found = {i: dictionary.get(i) for i in words}
    assert [i for i, e in found.items() if e is None] == []
    assert [i for i, e in found.items() if not e.senses[0].hi] == []


@pytest.mark.parametrize("word, first", [("kalama.n", "pen"), ("BAratIya.adj", "Indian"), ("DAvana.n", "running"), ("vAdana.n", "o'clock"),
                                         ("leKikA.n", "woman writer")])
def test_our_sense_comes_before_the_rare_one_of_the_dictionaries(word, first):
    assert first in dictionary.get(word).senses[0].en


def test_pause_and_ascetic_are_two_words():
    pause, ascetic = dictionary.get("yati.n"), dictionary.get("yati.n.2")
    assert (pause.nominal.genders, ascetic.nominal.genders) == (["f"], ["m"])
    assert not any("ascetic" in s.en for s in pause.senses)
    assert sum("ascetic" in s.en for s in ascetic.senses) >= 1


def test_running_and_washing_are_one_entry():
    neuter = [e.id for e in dictionary.by_lemma("DAvana", "n") if e.nominal.genders == ["n"]]      # the masculine is a falcon
    assert neuter == ["DAvana.n"]


def test_no_is_a_word_and_not_false():
    """Plain YAML reads `lemma: no` as the truth value."""
    assert dictionary.get("no.ind").lemma.slp1 == "no"


def test_missing_hindi_is_listed_by_frequency():
    lines = (paths.data_dir() / "dictionary_missing_hindi.tsv").read_text(encoding="utf-8").splitlines()[1:]
    ranks = [int(line.split("\t")[0]) for line in lines]
    assert ranks == sorted(ranks) and len(ranks) > 1000


def test_lines_of_content_meanings_open_their_entries():
    """Every line that the build has used stands in its entry, in the order of the files, after our glosses and before all other senses."""
    from sanstok import paths
    from sanstok.dictionary.sources import meanings
    from sanstok.dictionary.store import aliases
    folder = paths.content_dir() / "meanings"
    report = json.loads((paths.data_dir() / "dictionary.BUILD.json").read_text("utf-8"))["meanings"]
    if report.get("digest") != meanings.digest(folder):
        pytest.skip("content/meanings has changed since the build")
    glosses = {given["id"]: len(given["senses"]) for given in _core()}
    unused = {(x["file"], x["line"]) for x in (*report["not_used"], *report["said_already"])}
    wanted: dict[str, list] = {}
    for line in meanings.lines(folder):
        if (line.file, line.number) not in unused:
            entry = dictionary.get(aliases().get(f"{line.id}|{line.sense.en}", line.id))
            wanted.setdefault(entry.id, []).append((line.sense.hi, line.sense.en))
    wrong = {}
    for entry_id, senses in wanted.items():
        first = glosses.get(entry_id, 0)
        got = [(s.hi, s.en) for s in dictionary.get(entry_id).senses[first:first + len(senses)]]
        if got != senses:
            wrong[entry_id] = got
    assert not wrong


def test_no_line_of_content_meanings_is_lost():
    """A line that finds no entry would vanish without a word to its writer; one that repeats a gloss is named in the report."""
    report = json.loads((paths.data_dir() / "dictionary.BUILD.json").read_text("utf-8"))["meanings"]
    assert report["not_used"] == []
    assert report["used"] + len(report["said_already"]) == report["lines"]


# ---------------------------------------------------------------- ids that have moved

def _table(name: str) -> list[list[str]]:
    text = files("sanstok.dictionary").joinpath(name).read_text(encoding="utf-8")
    return [line.split("\t") for line in text.splitlines() if line and line[0] != "#"]


def test_an_id_never_opens_another_word(db):
    """An old id must not be given to a new entry, and an id that is kept must be there."""
    given = {i for i, in db.execute("SELECT id FROM entry")}
    assert [old for old, *_ in _table("aliases.tsv") if old in given] == []
    assert [i for _, i, _ in _table("kept_ids.tsv") if i not in given] == []


@pytest.mark.parametrize(("old", "new", "english"), [
    ("taRqula.adj", "taRqula.n", "rice"), ("maRqala.adj", "maRqala.n", "circle"), ("maRqala.n", "maRqala.n", "circle"), ("daMzwra.adj", "daMzwrA.n", "tusk"),
    ("nAla.adj", "nAla.n.2", "stalk"), ("jAraRa.adj", "jAraRa.n.2", "mercury"), ("nAla.n", "nAla.n", "umbilical"), ("gErika.adj", "gErika.n.2", "red ochre"), ("gErika.n", "gErika.n", "ascetics"),
    ("vfTak.ind", "vfTA.ind", "in vain"), ("aBayA.name", "aBayA.n", "myrobalan"), ("bahizpavamAna.adj", "bahizpavamAna.n", "chant"),
    ("saMs-kf.v8", "sam-kf.v8", "to refine"), ("saMs-kf.v8.2", "sam-kf.v8.2", ""), ("pariz-kf.v8", "pari-kf.v8", "to adorn"), ("samalam-kf.v8", "sam-alam-kf.v8", "to adorn"),
    ("Srad-hA.v3", "Srad-DA.v3", "to believe"), ("sam-ud-sfj.v4", "sam-ud-sfj.v6", "to abandon"), ("vip.v1", "vep.v1", "to tremble"),
    ("df.v6.2", "dF.v9.2", "to tear"), ("gF.v6.2", "gal.v10", "to filter"), ("jf.v1.2", "jF.v9.2", "mercury"), ("muh.v4.3", "muc.v6.3", "released"),
    ("duz.v4.3", "duh.v2.3", "to milk"), ("aBi-sek.v1.2", "aBi-sic.v6.2", ""), ("uqqI.v4", "ud-qI.v4", "to fly"), ("pra-i.v2.2", "pra-Ap.v5.3", "to lead"), ("pra-Ap.v5.2", "pra-Ap.v5.2", "to wish to get"),
    ("vasu.n.2", "vasu.n", "wealth"), ("vasu.n.3", "vasu.n.3", "radiance"), ("atIsAra.n", "atisAra.n", "diarrhoea"), ("kzatra.n.2", "kzatra.n", "warrior"),
    ("namaskAra.n.2", "namaskAra.n", "salutation"), ("yAdfSa.adj.2", "yAdfSa.adj", "as"), ("kadala.n.2", "kadalI.n", "banana"), ("kadala.n", "kadalI.n", "banana"), ("golaka.n.2", "golaka.n", "ball"),
    ("diti.name.2", "diti.name", "Diti"), ("ganDamAdana.name", "ganDamAdana.n", "mountain"),
])
def test_an_old_id_opens_its_word(old, new, english):
    entry = dictionary.get(old)
    assert entry.id == new
    assert any(english in s.en for s in entry.senses)


def test_uses_of_joined_entries_are_counted_together():
    """In the corpus: saMskf 585 times and saNkf 15, SradDA 355, vfTak 311; the first and the last were split over two entries."""
    assert dictionary.get("sam-kf.v8").count >= 600
    assert dictionary.get("Srad-DA.v3").count > 350
    assert dictionary.get("vfTA.ind").count > 300


@pytest.mark.parametrize("one, other", [("AgnIDra.n", "AgnIDra.n.2"), ("dAtf.adj", "dAtf.n"), ("A-gE.v1", "A-i.v2"), ("upa-gE.v1", "upa-i.v2"),
                                        ("vi-vas.v1", "vi-ucC.v6"), ("vi-vas.v1", "vi-vas.v2"), ("maRqala.n", "maRqala.adj.2"), ("jAraRa.n.2", "jAraRa.adj.2")])
def test_words_that_stay_apart(one, other):
    """Another gender (the priest, his place), another table (dAtrI), another verb (AgAt "came", AgAyati "sang")."""
    a, b = dictionary.get(one), dictionary.get(other)
    assert a.id == one and b.id == other
    assert a.senses[0].en != b.senses[0].en


def test_each_half_of_a_split_entry_has_its_own_lines():
    assert "to come" in dictionary.get("A-i.v2").senses[0].en and "sing" in dictionary.get("A-gE.v1").senses[0].en
    assert "digesting" in dictionary.get("jAraRa.adj.2").senses[0].en and "mercury" in dictionary.get("jAraRa.n.2").senses[0].en
    assert "to dawn" in dictionary.get("vi-ucC.v6").senses[0].en and "live away" in dictionary.get("vi-vas.v1").senses[0].en


# ---------------------------------------------------------------- verbs: prefix, root, stem

def _verbs(db, limit=-1):
    from sanstok.contracts import VerbSpec
    for i, lemma, raw in db.execute("SELECT id, lemma, json_extract(body, '$.verb') FROM entry WHERE json_extract(body, '$.verb') IS NOT NULL "
                                    "ORDER BY rank IS NULL, rank, n LIMIT ?", (limit,)).fetchall():
        yield i, lemma, VerbSpec(**json.loads(raw))


def test_headword_of_a_prefix_verb_is_prefix_and_root(db):
    from sanstok.dictionary.prefixes import canonical, spellings
    wrong = {i: lemma for i, lemma, v in _verbs(db) if v.prefixes and not v.derived
             and normalize(lemma) not in {normalize(x) for x in spellings(tuple(map(canonical, v.prefixes)), v.root)}}
    assert {i for i in wrong if "parA-ay" not in i} == set()              # palAy: l for r, 8.2.19


@pytest.mark.parametrize(("entry_id", "lemma"), [
    ("upa-DA.v3", "upaDA"), ("A-karR.v10", "AkarR"), ("prati-DA.v3", "pratiDA"), ("nis-SI.v2", "niHSI"), ("ud-pA.v1", "utpA"), ("pra-brU.v2", "prabrU"),
    ("anu-brU.v2", "anubrU"), ("upa-hve.v1", "upahve"), ("sam-kf.v8", "saMskf"), ("pari-kf.v8", "parizkf"), ("sam-pUj.v10", "sampUj"), ("ud-tF.v1", "uttF"),
    ("ud-qI.v4", "uqqI"), ("pra-ud-qI.v4", "proqqI"),
])
def test_headwords(entry_id, lemma):
    assert dictionary.get(entry_id).lemma.slp1 == lemma


def test_every_prefix_is_a_known_one(db):
    """The 22 of the grammar, the words that behave like them, and what 5.4.50 makes with -I, -U or -sAt."""
    from sanstok.dictionary.prefixes import PARTICLES, PREFIXES, canonical
    known = {*PREFIXES, *PARTICLES, "acCA", "aram", "vazaw", "hiM", "hum", "huM", "bahis", "svAhA", "pfTak"}
    odd = {p for _, _, v in _verbs(db) for p in map(canonical, v.prefixes) if p not in known and p[-1] not in "IUA" and not p.endswith("sAt")}
    assert not odd & {"saMs", "pariz", "pratisaMs", "aBisaMs", "samalam", "anuvazaw", "upopa", "vipra", "atyati", "prapra", "parI", "pratI"}
    assert not {p for p in odd if p.startswith(("sam", "saM", "pari", "prati", "aBi", "upa", "anu", "ati"))} - {"upas", "aBihiN", "paryagni", "pariDi", "uparini"}


# cal, jval, Sam ...: the grammar shortens the vowel of some causatives (6.4.92), the texts write both. The forms engine gives both.
def _short(word: str) -> str:
    return normalize(word).translate(str.maketrans("AIU", "aiu"))


def test_a_derived_stem_belongs_to_its_root(db):
    """Among the 10,000 commonest verbs: the third singular that the forms engine makes begins with the headword."""
    forms = pytest.importorskip("sanstok.forms")
    wrong, seen = {}, 0
    for i, lemma, verb in _verbs(db, 10_000):
        if verb.derived in ("causative", "desiderative"):
            seen += 1
            made = [f.text.slp1 for f in forms.conjugate_cell(verb, "lat", 3, 1)]
            if not any(_short(f).startswith(_short(lemma)) for f in made):
                wrong[i] = (lemma, made)
    assert seen > 1000
    assert set(wrong) <= KNOWN_TO_DIFFER, {i: w for i, w in wrong.items() if i not in KNOWN_TO_DIFFER}


# The headword is right and the engine is not: A + Irtsati is ertsati (6.1.87), vizwamBayati and pratizvAday have the z of 8.3.65 and following.
KNOWN_TO_DIFFER = {"A-fD.v5.2", "vi-stamB.v9.2", "prati-svad.v1.2"}


# ---------------------------------------------------------------- nouns: gender and number

@pytest.mark.parametrize(("entry_id", "genders"), [
    ("taRqula.n", ["m"]), ("daMzwrA.n", ["f"]), ("nAla.n.2", ["m", "n"]), ("gErika.n.2", ["n"]), ("maRqapa.n", ["m", "n"]), ("haritAla.n.2", ["n"]),
    ("kiwwa.n", ["n"]), ("maRqala.n", ["n"]), ("dAqima.n", ["m", "n"]), ("tuza.n", ["m"]), ("sarzapa.n", ["m"]), ("Sigru.n.2", ["m"]), ("kUzmARqa.n", ["m"]),
    ("zazwika.n.2", ["m"]), ("bahizpavamAna.n", ["m", "n"]), ("aBayA.n", ["f"]), ("rE.n", ["m"]), ("maRqala.adj.2", ["m", "f", "n"]),
])
def test_gender_of_nouns_that_were_adjectives(entry_id, genders):
    assert dictionary.get(entry_id).nominal.genders == genders


@pytest.mark.parametrize("entry_id", ["aSvin.n", "mitrAvaruRa.n", "agnIzoma.n", "dyAvApfTivI.n", "rodasI.n", "dampati.n", "sUryAcandramas.n"])
def test_pairs_stand_in_the_dual(entry_id):
    assert dictionary.get(entry_id).nominal.only_number == 2


def test_the_noun_table_reaches_the_entries():
    """Every row of sources/nouns.tsv: a gender, and the dual. Two rows for one word share an entry, and it has the genders of both."""
    text = files("sanstok.dictionary.sources").joinpath("nouns.tsv").read_text(encoding="utf-8")
    wrong = []
    for ref, lemma, genders, number, _ in (line.split("\t") for line in text.splitlines() if line and line[0] != "#"):
        found = [e for i in dictionary.by_lemma(lemma) if (e := dictionary.get(i.id)).nominal and e.pos in ("n", "name")]
        if found and not any(set(genders) & set(e.nominal.genders) and (e.nominal.only_number == 2) == (number == "2") for e in found):
            wrong.append((ref, lemma, genders, [(e.id, e.nominal.genders, e.nominal.only_number) for e in found]))
    assert wrong == []


# ---------------------------------------------------------------- spellings of the sources

@pytest.mark.parametrize("written, entry_id", [("sampUjay", "sam-pUj.v10"), ("vfTak", "vfTA.ind"), ("atIsAra", "atisAra.n"), ("daMzwra", "daMzwrA.n"),
                                               ("saNkIrtay", "sam-kFt.v10"), ("niDyA", "ni-DyE.v1"), ("prAh", "pra-brU.v2")])
def test_a_word_is_found_as_the_source_spells_it(written, entry_id):
    """The headword follows the grammar, the reader looks up what the corpus list has."""
    assert entry_id in [e.id for e in dictionary.by_lemma(written)]
    assert entry_id in [h.entry.id for h in dictionary.search(written).hits]

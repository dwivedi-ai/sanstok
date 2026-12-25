"""The whole corpus. Skipped when data/corpus.db is not built.

Expected figures were counted by others straight from the DCS files and written down before this module existed:
docs/research_notes, How to write correct Sanskrit/04_finite_verb.md and Early code check/02_dictionary.md.
They show that nothing was lost or misread on the way in. They do not show that DCS itself is right.
"""

import time
from statistics import median

import pytest

from sanstok import corpus
from sanstok.contracts import Features, VerbSpec
from sanstok.corpus import store

pytestmark = pytest.mark.usefixtures("full")

# Finite forms in all, then percent of lat, lan, lit, lun, lrt, lut, lot, vidhilin.
FINITE = {
    "Hitopadeśa": (2_353, 58.1, 4.2, 11.1, 0.2, 3.1, 0.0, 14.3, 8.7),
    "Tantrākhyāyikā": (636, 44.3, 19.8, 11.9, 1.7, 6.1, 0.3, 12.1, 3.3),
    "Śukasaptati": (871, 42.6, 3.4, 27.7, 2.2, 5.4, 0.2, 14.8, 3.4),
    "Bṛhatkathāślokasaṃgraha": (4_803, 32.1, 25.3, 6.1, 6.5, 3.1, 0.6, 19.9, 5.1),
    "Daśakumāracarita": (2_237, 23.3, 28.6, 8.9, 14.8, 8.0, 0.1, 10.9, 4.9),
    "Kathāsaritsāgara": (16_283, 21.2, 19.6, 30.5, 9.2, 4.2, 0.3, 10.2, 3.8),
    "Manusmṛti": (3_418, 38.4, 1.1, 3.5, 0.2, 0.8, 0.0, 1.8, 54.0),
}


def _finite(work: str) -> dict[str | None, int]:
    """By tense as the notes count them: by tag alone, so passive aorists (akari) fall under the perfect, which is wrong."""
    rows = store.connection().execute(
        """SELECT feats.id, feats.tag, count(*) FROM work JOIN chapter ON chapter.work = work.id JOIN line ON line.chapter = chapter.id
           JOIN token ON token.line = line.id JOIN feats ON feats.id = token.feats WHERE work.title = ? GROUP BY 1""", (work,),
    )
    out: dict[str | None, int] = {}
    for feats, tag, n in rows:
        found = store.tags()[feats][1]
        if found.person:
            past = "Tense=Past" in tag and "Mood=Ind" in tag
            aorist = "Formation=" in tag and "Formation=peri" not in tag
            tense = ("lun" if aorist else "lit") if past else "other" if "Mood=Jus" in tag else found.lakara
            out[tense] = out.get(tense, 0) + n
    return out


@pytest.mark.parametrize("work", FINITE)
def test_tenses_agree_with_the_count_in_the_notes(work):
    total, *shares = FINITE[work]
    found = _finite(work)
    assert abs(sum(found.values()) - total) <= 0.01 * total
    for lakara, share in zip(("lat", "lan", "lit", "lun", "lrt", "lut", "lot", "vidhilin"), shares, strict=True):
        assert abs(100 * found.get(lakara, 0) / total - share) < 0.1, lakara


def test_every_word_was_read():
    meta = dict(store.connection().execute("SELECT key, value FROM meta"))
    assert int(meta["words"]) == 5_801_761


@pytest.mark.parametrize(("word", "pos", "n"), [
    ("amla", "adj", 932), ("vaRij", "n", 668), ("prativac", "v", 577), ("sidDi", "n", 2_287), ("sAPalya", "n", 22),
    ("duHKita", "adj", 544), ("pOra", "n", 484), ("nAgarika", "n", 19), ("plu", "v", 301), ("utplu", "v", 40),
])
def test_word_counts_agree_with_the_notes(word, pos, n):
    """A little lower at most: test sentences are not counted."""
    assert 0.97 * n - 1 <= corpus.lemma_count(word, pos) <= n


@pytest.mark.parametrize(("ours", "dcs"), [("saNkzepa", "saMkzepa"), ("saNKyA", "saMKyA"), ("saNgam", "saMgam")])
def test_both_spellings_get_the_same_answer(ours, dcs):
    assert corpus.lemma_count(ours) == corpus.lemma_count(dcs) > 100
    assert corpus.rank(ours) == corpus.rank(dcs)
    assert corpus.examples(ours) == corpus.examples(dcs) != []


def test_a_wrong_form_is_absent_and_the_right_one_common():
    assert corpus.form_count("BartAram") > 300
    assert corpus.form_count("BartAram", "Bartf", Features(pos="n", case=2, number=1, gender="m")) > 300
    assert corpus.form_count("Bartaram") == 0


def test_common_verbs_are_reached_by_root_and_class():
    assert corpus.verb_count(VerbSpec(root="gam", gana=1)) > 10_000
    assert corpus.verb_count(VerbSpec(root="gam", gana=1, prefixes=["A"])) > 3_000
    assert corpus.verb_count(VerbSpec(root="kaT", gana=10)) > 1_000
    be, throw = (corpus.verb_count(VerbSpec(root="as", gana=g)) for g in (2, 4))
    assert be > 30_000 and throw < 400


def test_forms_of_a_tenth_class_verb_are_counted_by_id():
    ids = [w.id for w in corpus.verb_lemmas(VerbSpec(root="kaT", gana=10))]
    tells = Features(pos="v", lakara="lat", voice="active", person=3, number=1)
    assert corpus.form_count("kaTayati", ids=ids, features=tells) > 50
    assert corpus.form_count("kaTayati", "kaT") == 0


def test_our_everyday_verbs_are_found_where_dcs_files_them():
    """The present forms are those of content/glosses, checked there against the grammars."""
    for spec, form in (
        (VerbSpec(root="kam", gana=1), "kAmayate"), (VerbSpec(root="gup", gana=1), "gopAyati"),
        (VerbSpec(root="siv", gana=4), "sIvyati"), (VerbSpec(root="sparD", gana=1), "sparDate"),
        (VerbSpec(root="kf", gana=8, prefixes=["sam"]), "saMskaroti"), (VerbSpec(root="ay", gana=1, prefixes=["parA"]), "palAyate"),
    ):
        assert corpus.form_count(form, ids=[w.id for w in corpus.verb_lemmas(spec)]) > 0, form


def test_verbs_with_prefixes_are_parted_by_class():
    """vikaroti "changes" and vikirati "scatters" are both vikf in DCS."""
    changes, scatters = (corpus.verb_lemmas(VerbSpec(root=r, gana=g, prefixes=["vi"])) for r, g in (("kf", 8), ("kF", 6)))
    assert [w.id for w in changes] == [163249] and [w.id for w in scatters] == [163254]


def test_verbs_may_be_written_with_hyphens():
    for written, dcs in (("A-gam", "Agam"), ("ni-sad", "nizad"), ("ud-sTA", "utTA"), ("sam-A-gam", "samAgam")):
        assert corpus.lemma_count(written, "v") == corpus.lemma_count(dcs, "v") > 50, written


def test_participles_have_counts_of_their_own():
    for word in ("gata", "jAta", "mukta", "badDa", "krudDa", "tfpta"):
        assert corpus.lemma_count(word, "adj") > 100, word


def test_test_sentences_come_in_the_promised_number():
    for prose in (True, False):
        for part in ("dev", "held_out"):
            found = corpus.gold_sample(10_000, prose=prose, part=part)
            assert len(found) == 500
            assert max(sum(s.work.id == w for s in found) for w in {s.work.id for s in found}) <= 150


def test_examples_of_common_words_are_for_beginners():
    for word in ("gam", "vac", "rAjan", "pustaka", "jala", "gfha", "mitra", "bAla", "nadI", "Pala"):
        found = corpus.examples(word)
        assert found, word
        assert all(e.period != "vedic" and len(e.words) <= 14 for e in found), word


def test_single_lookups_take_under_two_milliseconds():
    words = [w for w, in store.connection().execute("SELECT slp1 FROM lemma WHERE n > 5 ORDER BY id LIMIT 300 OFFSET 2000")]
    words += ["tad", "ca", "kf", "BU", "as", "gam", "rAjan", "sarva"] * 5
    asks = {
        "lemma_count": corpus.lemma_count, "rank": corpus.rank, "form_count": corpus.form_count,
        "follows": lambda w: corpus.follows(w, "ca"), "examples": corpus.examples,
    }
    for ask in asks.values():
        ask("deva")
    for name, ask in asks.items():
        times = []
        for word in words:
            start = time.perf_counter()
            ask(word)
            times.append(time.perf_counter() - start)
        assert median(times) < 0.002 and median(times[-40:]) < 0.002, name

"""The public functions on a corpus of six chapters: they agree with each other and with a few facts read in the texts.

Not covered: whether DCS's own analyses are right.
"""

import json
import threading

import pytest

from sanstok import corpus
from sanstok.contracts import Features, VerbSpec
from sanstok.paths import MissingData
from sanstok.text import normalize


def test_missing_database_is_a_clear_error(tmp_path, monkeypatch):
    monkeypatch.setenv("SANSTOK_DATA", str(tmp_path))
    with pytest.raises(MissingData):
        corpus.lemma_count("deva")


def test_counts_of_a_word_take_every_spelling_of_it(small):
    assert corpus.lemma_count("tatas", "ind") == corpus.lemma_count("tataH", "ind") > 0
    assert corpus.lemma_count("asmad", "pron") == corpus.lemma_count("mad", "pron") > 0
    assert corpus.lemma_count("nosuchword") == 0
    assert corpus.rank("nosuchword") is None
    assert {corpus.rank("ca", "ind"), corpus.rank("tad", "pron")} == {1, 2}


# DCS writes saMcar, saMDi, saMjAtaH; the program writes saYcar, sanDi, saYjAtaH.
def test_both_spellings_of_a_nasal_get_the_same_answer(small):
    assert corpus.lemma_count("saMcar", "v") == corpus.lemma_count("saYcar", "v") == 2
    assert corpus.rank("saMDi", "n") == corpus.rank("sanDi", "n") is not None
    assert corpus.form_count("saMjAtaH") == corpus.form_count("saYjAtaH") > 0
    assert corpus.form_count("saMjAtaH", "saYjan") == corpus.form_count("saYjAtaH", "saMjan") > 0
    assert corpus.examples("saMkula") == corpus.examples("saNkula") != []
    assert corpus.follows("saMcar", "ca") == corpus.follows("saYcar", "ca")


def test_words_come_in_our_spelling_and_keep_that_of_dcs(small):
    word, = corpus.homonyms("saMDi", "n")
    assert (word.lemma, word.dcs) == ("sanDi", "saMDi")
    for sentence in corpus.sentences():
        for w in sentence.words:
            assert (normalize(w.form), normalize(w.lemma)) == (w.form, w.lemma)


def test_participles_count_as_adjectives_too(small):
    every = sum(w.features.krt == "ta" and w.form.startswith("gat") for s in corpus.sentences() for w in s.words
                if w.lemma == "gam")
    assert 0 < corpus.lemma_count("gata", "adj") <= every             # test sentences are not counted


def test_a_word_that_dcs_puts_in_another_class_is_still_found(small):
    """sva is an adjective there, namas a noun; a verb is never offered for a noun."""
    assert corpus.lemma_count("sva", "pron") == corpus.lemma_count("sva", "adj") > 0
    assert corpus.lemma_count("gam", "n") == 0


def test_homonyms_are_kept_apart_and_totals_add_up(small):
    """DCS has as "be" (156122) and as "throw" (156123), kf "do" (156168) and kf "scatter" (156169)."""
    for verb in ("as", "kf"):
        words = corpus.homonyms(verb, "v")
        assert len({w.id for w in words}) == len(words)
        assert sum(w.count for w in words) == corpus.lemma_count(verb, "v")
    assert [w.id for w in corpus.verb_lemmas(VerbSpec(root="as", gana=2))] == [156122]


def test_form_count_reads_the_features(small):
    genitive = Features(pos="pron", case=6, number=1, gender="m")
    assert 0 < corpus.form_count("tasya", "tad", genitive) <= corpus.form_count("tasya")
    assert corpus.form_count("tasya", "tad", Features(pos="pron", case=3)) == 0
    assert corpus.form_count("tasya", "yad") == 0
    assert corpus.form_count("BAratEH") == 0


def test_satyam_vada_is_there_as_spoken(small):
    """Taittiriya Upanisad 1.11.1: satyam vada, dharmam cara."""
    line = next(s for s in corpus.sentences("Taittirīyopaniṣad", held_out=True) if s.text == "satyam vada")
    vada = next(w for w in line.words if w.form == "vada")
    assert (vada.lemma, vada.features.lakara, vada.features.person) == ("vad", "lot", 2)
    assert line.text[vada.start:vada.end] == "vada"
    assert line.work.period == "vedic"


def test_examples_come_whole_short_and_sourced(small):
    found = corpus.examples("gam", limit=3)
    assert len(found) == 3
    for example in found:
        assert example.hits and all(example.words[n].lemma == "gam" for n in example.hits)
        assert 3 <= len(example.words) <= 14
        assert example.location and example.source.id == "dcs"
        assert example.period != "vedic"
    past = corpus.examples("gam", Features(pos="v", krt="ta"))
    assert past and all(e.words[n].features.krt == "ta" for e in past for n in e.hits)


def test_examples_show_different_forms_first(small):
    found = corpus.examples("vac", limit=3)
    assert len({e.words[e.hits[0]].form for e in found}) > 1


def test_examples_of_one_homonym(small):
    be = [w.id for w in corpus.homonyms("as", "v")][:1]
    for example in corpus.examples("as", ids=be):
        assert all(example.words[n].lemma_id == be[0] for n in example.hits)


def test_words_point_into_the_text(small):
    for sentence in corpus.sentences(prose=True):
        for word in sentence.words:
            if word.seen and word.start is not None:
                assert 0 <= word.start < word.end <= len(sentence.text)


def test_test_sentences_are_fixed_clean_and_kept_out_of_examples(small):
    dev, held = corpus.gold_sample(20), corpus.gold_sample(20, part="held_out")
    assert dev and held
    assert dev == corpus.gold_sample(20)
    assert not {s.id for s in dev} & {s.id for s in held}
    assert all(s.complete and s.register == "prose" and all(w.seen for w in s.words) for s in dev + held)
    assert not {s.id for s in held} & {s.id for s in corpus.sentences()}
    shown = {e.id for w in ("tad", "ca", "gam", "vac", "rAjan", "kf") for e in corpus.examples(w, limit=5)}
    assert not shown & {s.id for s in dev + held}


def test_neighbours(small):
    assert corpus.follows("nosuch", "ca") == 0.0
    assert corpus.follows("tad", "ca") > corpus.follows("ca", "tad") - 5
    assert corpus.follows("ca", "ca") < 0


def test_many_threads_can_ask_at_once(small):
    expected = corpus.lemma_count("tad", "pron"), [e.id for e in corpus.examples("gam")]
    wrong, errors = [], []

    def ask():
        try:
            for _ in range(20):
                if (corpus.lemma_count("tad", "pron"), [e.id for e in corpus.examples("gam")]) != expected:
                    wrong.append(1)
        except Exception as error:                 # a thread must report, not die silently
            errors.append(error)

    threads = [threading.Thread(target=ask) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert not wrong and not errors


def test_the_database_cannot_be_written(small):
    from sanstok.corpus import store
    with pytest.raises(Exception, match="readonly|query_only|read-only"):
        store.connection().execute("DELETE FROM lemma")


def test_features_in_the_database_are_our_features(small):
    from sanstok.corpus import store
    for text, in store.connection().execute("SELECT features FROM feats"):
        Features(**json.loads(text))

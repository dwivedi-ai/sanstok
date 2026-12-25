from __future__ import annotations

import pytest

from sanstok import writing as w

TEN_WORDS = "अहं ग्रामे वसामि । मम गृहे माता पिता च स्तः । तत्र ॥ १ ॥"      # dandas and numbers are not words


def test_a_sample_from_start_to_end(clock):
    piece = w.start_sample()
    assert piece.kind == "sample" and piece.id == "2026-12-24-sample"
    assert w.running_sample().piece_id == piece.id
    clock.forward(minutes=5)
    w.save(piece.model_copy(update={"text": TEN_WORDS}))
    clock.forward(minutes=5)
    sample = w.end_sample(piece.id)
    assert (sample.words, sample.seconds, sample.words_per_minute, sample.late) == (10, 600, 1.0, False)
    assert sample.accuracy is None and sample.range == {}
    assert w.running_sample() is None
    assert w.get(piece.id).status == "finished"
    clock.forward(minutes=5)
    assert w.end_sample(piece.id) == sample                                 # ending twice changes nothing


def test_the_last_words_can_arrive_with_the_end(clock):
    piece = w.start_sample("एकाकी")
    clock.forward(minutes=1)
    assert w.end_sample(piece.id, TEN_WORDS).words == 10
    assert w.get(piece.id).text == TEN_WORDS


def test_words_written_after_the_time_do_not_count_but_are_kept(clock):
    piece = w.start_sample()
    clock.forward(minutes=14)
    piece = w.save(piece.model_copy(update={"text": TEN_WORDS}))
    clock.forward(hours=3)
    sample = w.end_sample(piece.id, TEN_WORDS + " " + TEN_WORDS)
    assert (sample.words, sample.seconds, sample.late) == (10, 900, True)
    assert w.get(piece.id).text == TEN_WORDS + " " + TEN_WORDS


def test_nothing_saved_in_time(clock):
    piece = w.start_sample()
    clock.forward(days=1)
    sample = w.end_sample(piece.id, TEN_WORDS)
    assert (sample.words, sample.words_per_minute, sample.late) == (0, 0.0, True)


def test_ending_at_once_does_not_divide_by_zero(clock):
    assert w.end_sample(w.start_sample().id).words_per_minute == 0.0


def test_scores_are_filled_in_later_and_samples_listed_in_order(clock):
    ids = []
    for _ in range(3):
        piece = w.start_sample()
        clock.forward(minutes=15)
        w.end_sample(piece.id, TEN_WORDS)
        clock.forward(days=1)
        ids.append(piece.id)
    w.score_sample(ids[1], accuracy=0.8, range={"case.4": 2})
    found = w.samples()
    assert [s.piece_id for s in found] == ids
    assert (found[1].accuracy, found[1].range) == (0.8, {"case.4": 2})
    assert found[1].words == 10


def test_an_ordinary_piece_is_not_a_sample():
    piece = w.create("journal", "x")
    with pytest.raises(w.NotFound):
        w.end_sample(piece.id)


def test_a_damaged_record_is_not_a_sample(pieces):
    piece = w.start_sample()
    about = pieces / piece.id / "about.yaml"
    about.write_text(about.read_text(encoding="utf-8").replace("started: '", "started: 'x"), encoding="utf-8")
    with pytest.raises(w.NotFound):
        w.get_sample(piece.id)
    assert w.samples() == [] and w.running_sample() is None


def test_a_timed_piece_stays_one_and_no_other_becomes_one(clock):
    piece = w.start_sample()
    saved = w.save(piece.model_copy(update={"kind": "essay", "text": TEN_WORDS}))
    assert saved.kind == "sample" and saved.text == TEN_WORDS and w.running_sample().piece_id == piece.id
    other = w.create("essay", "x")
    assert w.save(other.model_copy(update={"kind": "sample"})).kind == "essay"
    assert w.save(other.model_copy(update={"kind": "letter"})).kind == "letter"


def test_what_was_measured_can_be_read_after_corrections(clock):
    piece = w.start_sample()
    sample = w.end_sample(piece.id, TEN_WORDS)
    w.save(w.get(piece.id).model_copy(update={"text": "अन्यत्"}))
    assert w.measured_text(w.get_sample(piece.id)) == TEN_WORDS and sample.version == 2
    late = w.start_sample()
    clock.forward(days=1)
    assert w.measured_text(w.end_sample(late.id, TEN_WORDS)) == ""

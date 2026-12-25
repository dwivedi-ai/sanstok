"""The search box: everyday Hindi and English words, and Sanskrit in every spelling a beginner may type."""

from pathlib import Path

import pytest

from sanstok import dictionary

_LINES = [line.split("\t") for line in Path(__file__).with_name("queries.tsv").read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]


def name(entry_id: str) -> str:
    """vfkza.n -> vfkza, A-gam.v1 -> A-gam"""
    return entry_id.split(".")[0]


def found(q: str, **options) -> list[str]:
    return [name(h.entry.id) for h in dictionary.search(q, **options).hits]


@pytest.mark.parametrize(("query", "lang", "answers"), _LINES, ids=[line[0] for line in _LINES])
def test_everyday_word(query, lang, answers):
    assert found(query)[0] in answers.split()
    assert found(query, lang=lang)[0] in answers.split()


@pytest.mark.parametrize(("typed", "lemma"), [
    ("देव", "deva"), ("deva", "deva"), ("vṛkṣa", "vfkza"), ("vRkSa", "vfkza"), ("vfkza", "vfkza"), ("vriksha", "vfkza"), ("vrksa", "vfkza"),
    ("jñāna", "jYAna"), ("jnana", "jYAna"), ("gyan", "jYAna"), ("ज्ञान", "jYAna"), ("rAjan", "rAjan"), ("राजन्", "rAjan"), ("vidyā", "vidyA"),
    ("vidya", "vidyA"), ("विद्या", "vidyA"), ("krishna", "kfzRa"), ("shiva", "Siva"), ("moksha", "mokza"), ("shanti", "SAnti"), ("dharma", "Darma"),
    ("ātman", "Atman"), ("atman", "Atman"), ("gam", "gam"), ("गम्", "gam"), ("likh", "liK"), ("लिख्", "liK"), ("pustaka", "pustaka"),
])
def test_lemma_in_any_spelling(typed, lemma):
    assert found(typed)[0] == lemma


@pytest.mark.parametrize(("typed", "lemma"), [
    ("गच्छति", "gam"), ("gacchati", "gam"), ("गच्छामि", "gam"), ("देवेषु", "deva"), ("deveṣu", "deva"), ("devesu", "deva"), ("देवाः", "deva"),
    ("रामेण", "rAma"), ("फलानि", "Pala"), ("jalam", "jala"), ("जलम्", "jala"), ("जलं", "jala"), ("vanam", "vana"), ("राज्ञः", "rAjan"),
    ("नद्याम्", "nadI"), ("लिखति", "liK"), ("पठामि", "paW"), ("करोति", "kf"), ("karoti", "kf"), ("पुस्तकानि", "pustaka"), ("अस्ति", "as"),
    ("ददाति", "dA"), ("शृणोति", "Sru"), ("पश्यति", "dfS"), ("मात्रा", "mAtf"), ("आगच्छति", "A-gam"),
])
def test_inflected_form(typed, lemma):
    hits = dictionary.search(typed).hits
    top = [name(h.entry.id) for h in hits[:3]]
    assert lemma in top
    assert next(h for h in hits if name(h.entry.id) == lemma).form is not None


@pytest.mark.parametrize(("typed", "answers"), [
    ("watre", "jala udaka vAri"), ("freind", "mitra saKi suhfd"), ("beautifull", "sundara SoBana"), ("moutain", "parvata giri"),
    ("elephnt", "gaja hastin"), ("pustka", "pustaka"), ("vrikhsa", "vfkza"), ("sundra", "sundara"),
])
def test_slip_of_the_finger(typed, answers):
    assert set(found(typed)[:5]) & set(answers.split())


@pytest.mark.parametrize(("typed", "answers"), [
    ("paani", "jala udaka vAri"), ("ghar", "gfha"), ("kitab", "pustaka granTa"), ("dost", "mitra saKi suhfd"), ("nadi", "nadI"), ("aag", "agni vahni"),
])
def test_hindi_in_latin_letters(typed, answers):
    assert set(found(typed)[:3]) & set(answers.split())


@pytest.mark.parametrize(("typed", "lemma"), [("pust", "pustaka"), ("पुस्त", "pustaka"), ("vidyā", "vidyAlaya"), ("nagar", "nagara")])
def test_beginning_of_a_word(typed, lemma):
    assert lemma in found(typed)[:8]


def test_spelling_with_and_without_anusvara():
    assert found("सुंदर") == found("सुन्दर")


def test_language_can_be_chosen():
    assert all(h.matched != "english" for h in dictionary.search("go", lang="hi").hits)
    assert found("go", lang="en")[0] == "gam"


@pytest.mark.parametrize("q", ["", "   ", "।", "?", "'; DROP TABLE entry; --", '"', "a" * 500, "क" * 300, "\x00", "🙂", "x*", "NEAR(", "%", "to "])
def test_strange_input_is_harmless(q):
    result = dictionary.search(q)
    assert result.query == q


def test_limit_and_order():
    hits = dictionary.search("water", limit=5).hits
    assert len(hits) == 5
    assert [h.score for h in hits] == sorted((h.score for h in hits), reverse=True)
    assert len({h.entry.id for h in hits}) == 5


def _ids(query, lang=None, limit=20):
    return [h.entry.id for h in dictionary.search(query, lang, limit).hits]


@pytest.mark.parametrize("query, groups", [
    ("future generations", [{"BAvin.adj", "Bavizyat.adj"}, {"santati.n", "prajAti.n", "prajA.n", "vaMSa.n"}]),
    ("my mother", [{"mAtf.n"}]),
    ("आने वाली पीढ़ी", [{"A-gam.v1", "A-yA.v2"}, {"santati.n", "vaMSa.n", "kula.n"}]),
    ("मेरी माँ", [{"mAtf.n"}]),
    ("meri maa", [{"mAtf.n"}]),
    ("अच्छा दोस्त", [{"sADu.adj", "sat.adj"}, {"mitra.n"}]),
    ("river bank", [{"nadI.n"}, {"tIra.n"}]),
])
def test_a_phrase_without_an_entry_gives_its_words(query, groups):
    """One of each group is there, and the words come in the order of the query."""
    found = _ids(query)
    places = [min((found.index(i) for i in group if i in found), default=None) for group in groups]
    assert None not in places, found
    assert len(found) <= 2 * len(query.split()) + 2
    if query != "आने वाली पीढ़ी":                                    # there the whole phrase has a hit of its own
        assert places == sorted(places)


def test_scores_follow_the_order_of_a_phrase():
    scores = [h.score for h in dictionary.search("good friend").hits]
    assert scores == sorted(scores, reverse=True)


def test_a_phrase_with_its_own_entry_comes_first():
    assert _ids("new year")[0] == "navavarza.n"
    assert "tyaj.v1" in _ids("give up")[:2]


@pytest.mark.parametrize("typed, meant", [
    ("maa", "mAtf.n"), ("pita", "pitf.n"), ("beta", "putra.n"), ("beti", "putrI.n"), ("bhai", "BrAtf.n"), ("behen", "svasf.n"), ("dost", "mitra.n"),
    ("pyaar", "sneha.n"), ("ghar", "gfha.n"), ("khushi", "harza.n"), ("dukh", "duHKa.n"), ("zindagi", "jIvana.n"), ("maut", "mftyu.n"),
    ("samay", "samaya.n"), ("samay", "kAla.n"), ("kal", "Svas.ind"), ("aaj", "adya.ind"), ("sach", "satya.n"), ("jhooth", "asatya.n"),
    ("kitab", "pustaka.n"), ("likhna", "liK.v6"), ("padhna", "paW.v1"), ("sochna", "cint.v10"), ("subah", "prAtar.ind"), ("paani", "jala.n"),
    ("yahan", "atra.ind"), ("jagah", "sTAna.n"), ("sunna", "Sru.v1"), ("jaanna", "jYA.v9"), ("hasna", "has.v1"), ("bhook", "kzuDA.n"),
    ("neend", "nidrA.n"), ("rona", "rud.v2"), ("duniya", "jagat.n"), ("kahan", "kutra.ind"), ("kehna", "kaT.v10")])
def test_hindi_typed_in_latin_letters(typed, meant):
    assert meant in _ids(typed)[:3]


def test_ghar_shows_no_scrap_of_sanskrit():
    assert not any(s.en.startswith("ṣaṇṇāṃ") for h in dictionary.search("घर").hits for s in h.entry.senses)

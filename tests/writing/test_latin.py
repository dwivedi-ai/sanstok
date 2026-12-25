from __future__ import annotations

import pytest

from sanstok.writing.latin import count_syllables, count_words, to_latin

SHLOKA = "जयन्ति ते सुकृतिनो रससिद्धाः कवीश्वराः । नास्ति येषां यशःकाये जरामरणजं भयम् ॥ २४ ॥"


def test_the_verse_as_the_notes_give_it():
    # docs/research_notes/Writing powerful Sanskrit/04_genres_and_lasting_texts.md, A4 (which writes / for the danda)
    assert to_latin(SHLOKA) == ("jayanti te sukṛtino rasasiddhāḥ kavīśvarāḥ | "
                                "nāsti yeṣāṃ yaśaḥkāye jarāmaraṇajaṃ bhayam || 24 ||")


def test_everything_else_stays():
    assert to_latin("a (b) — 🙂\n\nतत्र, \"इति\"\r\n") == "a (b) — 🙂\n\ntatra, \"iti\"\r\n"


def test_a_shloka_has_thirty_two_syllables():
    assert count_syllables(SHLOKA) == count_syllables(to_latin(SHLOKA)) == 32


@pytest.mark.parametrize("text, words", [("", 0), ("। ॥ १२ ॥ - 5", 0), ("रामः वनं गच्छति ।", 3), ("तत्रैव॥", 1)])
def test_words(text, words):
    assert count_words(text) == words

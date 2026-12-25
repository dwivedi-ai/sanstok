"""The Digital Corpus of Sanskrit (DCS) as evidence: how common a word or form is, real sentences, test sentences.

The corpus is 271 texts and 5.8 million words, read and tagged by one scholar, mostly verse, with much medicine,
alchemy and ritual. It shows what was written. It does not show that a form is correct, nor that a missing one is wrong.

How far to trust it. 300 words of classical texts were checked in context against docs/research_notes, by the machine
that wrote this module, not by a Sanskrit scholar. Errors in case, gender, number, tense or word class:

- 100 words of every kind: 4
- 100 inflected words of prose test sentences: 5
- 100 inflected words of all classical texts, drawn after the repairs named in `tags`: 0, one doubtful

So expect about one wrong tag in fifty words, more in prose than in epic verse; with samples this small the true rate
may be twice that. Dictionary words were right nearly always, cases that look alike and genders of adjectives least
often. A reader that disagrees with a test sentence is not always the one that is wrong.

Where to read more: `tags` what DCS does not mark and what is put right here; `align` how forms are checked against the
printed letters; `gold` how test sentences were chosen; `metre` how verse is told from prose; `works.tsv` genre, author
and period of each text, which are partly our own judgement; `picks` what makes a good example.
"""

from .make import build
from .models import CorpusExample, CorpusWord, GoldSentence, Homonym, Work
from .query import (
    agrees, examples, follows, form_count, gold_sample, homonyms, lemma_count, rank, sentences, verb_count, verb_lemmas, works,
)
from .works import PERIODS

__all__ = [
    "PERIODS", "CorpusExample", "CorpusWord", "GoldSentence", "Homonym", "Work", "agrees", "build", "examples", "follows",
    "form_count", "gold_sample", "homonyms", "lemma_count", "rank", "sentences", "verb_count", "verb_lemmas", "works",
]

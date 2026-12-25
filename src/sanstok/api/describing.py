"""Putting what the modules know into the short forms the screens show."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

from ..contracts import Analysis, Bi, Entry, Features, Reading, Sa, Sentence, Word, sa
from .parts import part
from .shapes import FoundForm, LineReading, LineSentence, LineWord, WordBrief, WordByWord
from .wording import NOUNS_FROM_VERBS, kind_of

dictionary, library_texts, text = part("dictionary"), part("library.texts"), part("text")
MOST_OTHERS = 8


def form_in_words(features: Features) -> Bi:
    made = NOUNS_FROM_VERBS.get(features.krt or "")
    if made is None:
        return library_texts.describe_form(features)
    rest = library_texts.describe_form(features.model_copy(update={"krt": None}))
    return Bi(hi=f"{made.hi}, {rest.hi}", en=f"{made.en}, {rest.en}") if features.case else made


def hindi_missing(entry: Entry) -> bool:
    return not any(s.hi for s in entry.senses)


def brief(entry: Entry) -> WordBrief:
    """The first meaning. Without Hindi it shows the English one, and says so, instead of an empty space."""
    first = entry.senses[0] if entry.senses else None
    en = first.en if first else ""
    return WordBrief(id=entry.id, lemma=entry.lemma, kind=kind_of(entry), meaning=Bi(hi=(first.hi if first else "") or en, en=en),
                     hindi_missing=not (first and first.hi), reviewed=bool(first and first.reviewed), level=entry.level, rank=entry.rank)


class Briefs:
    """Looks each word up once while one answer is put together."""

    def __init__(self) -> None:
        self._known: dict[str, WordBrief | None] = {}

    def get(self, entry_id: str | None) -> WordBrief | None:
        if entry_id is None:
            return None
        if entry_id not in self._known:
            entry = dictionary.get(entry_id)
            self._known[entry_id] = brief(entry) if entry else None
        return self._known[entry_id]

    def all(self, entry_ids: Iterable[str]) -> list[WordBrief]:
        return [found for i in dict.fromkeys(entry_ids) if (found := self.get(i))]


def found_form(analysis: Analysis, briefs: Briefs) -> FoundForm:
    return FoundForm(features=analysis.features, form=form_in_words(analysis.features), word=briefs.get(analysis.entry_id),
                     lemma=analysis.lemma, sure=analysis.source != "guess")


def _line_word(word: Word, briefs: Briefs) -> LineWord:
    chosen = word.analyses[word.chosen] if word.analyses else None
    others = [a for n, a in enumerate(word.analyses) if n != word.chosen][:MOST_OTHERS]
    said: dict[str, Any] = {"base": None, "word": None, "form": None, "features": None, "sure": False}
    if chosen:
        found = found_form(chosen, briefs)
        named = next((a.entry_id for a in word.analyses if a.lemma == chosen.lemma and a.entry_id), None)     # रचना, a name and an ordinary noun
        said = {"base": found.lemma, "word": found.word or briefs.get(named), "form": found.form, "features": found.features, "sure": found.sure, "members": chosen.members}
    return LineWord(index=word.index, start=word.start, end=word.end, surface=word.surface, text=word.text, joined_by=word.sandhi,
                    others=[found_form(a, briefs) for a in others], **said)


def _sentence(text: str, sentence: Sentence, briefs: Briefs) -> LineSentence:
    readings: Sequence[list[Word]] = [sentence.words, *sentence.alternatives]
    return LineSentence(start=sentence.start, end=sentence.end, text=text[sentence.start:sentence.end], certain=sentence.certain,
                        readings=[LineReading(words=[_line_word(w, briefs) for w in words]) for words in readings])


def word_by_word(reading: Reading) -> WordByWord:
    briefs = Briefs()
    return WordByWord(text=reading.text, script=reading.script, sentences=[_sentence(reading.text, s, briefs) for s in reading.sentences])


def clicked(reading: Reading) -> WordByWord:
    """A click on a word. Lessons and lists also show words as the dictionary has them, as पितृ or गम्, which is no form that
    stands in a sentence: the reader does not know it, or takes it for a rare word."""
    found = word_by_word(reading)
    words = [w for s in found.sentences for w in s.readings[0].words]
    if len(words) == 1 and (listed := _as_listed(words[0])):
        words[0].word, words[0].base, words[0].form, words[0].features, words[0].sure = brief(listed), listed.lemma, _BASIC, None, True
    return found


_BASIC = Bi(hi="मूल रूप, जैसा शब्दकोश में है", en="basic form, as the dictionary has it")


def _as_listed(word: LineWord) -> Entry | None:
    same = sorted(dictionary.by_lemma(text.to_slp1(word.surface)), key=lambda e: e.rank or _RARE)
    if word.word is None:
        return next(iter(same), None)
    root = next((e for e in same if e.verb), None)
    return root if root and (root.rank or _RARE) < (word.word.rank or _RARE) else None


_RARE = 10**9


def shown(pattern: str) -> Sa:
    """An answer of an exercise, whose `_` ties words that belong together, as it is written."""
    return sa(pattern.replace("_", " "))

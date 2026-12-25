"""Readings made by hand, so that the composer is tested without the reader: we say what the words are, not a program.

`write` gives the text a person would see; `read` gives the reading of such a text. The analyses come from the dictionary's
list of forms, as the reader's do, with every meaning a form can have.
"""

from __future__ import annotations

from sanstok import dictionary, reader, sandhi
from sanstok.contracts import Analysis, Features, Reading, Sentence, Token, Word, sa
from sanstok.text import align, deva, iast

STOPS = {".", "..", "?", "!"}
MARKS = STOPS | {","}
WITHOUT_AUGMENT = {"gamaH": ("gam.v1", 2, 1), "gamat": ("gam.v1", 3, 1), "kArzIH": ("kf.v8", 2, 1)}   # after mA; not in the list of forms
_made: dict[str, Reading] = {}


def write(slp1: str, style: str = "lasting", script: str = "devanagari") -> str:
    """`slp1` is a line of finished words apart: "bAlakaH pustakam paWati ." Returns the text as typed, and remembers its reading."""
    words = slp1.split()
    linked = sandhi.link(words, None, style)
    text = deva(linked.text) if script == "devanagari" else iast(linked.text)
    _made[text] = _reading(text, script, words, linked)
    return text


def read(text: str) -> Reading:
    return _made[text]


def use(monkeypatch) -> None:
    monkeypatch.setattr(reader, "read", read)


def _reading(text: str, script: str, words: list[str], linked) -> Reading:
    places = align(text)
    assert places.slp1 == linked.text, (places.slp1, linked.text)
    tokens, sentences, line = [], [], []
    for word, (start, end) in zip(words, linked.spans, strict=True):
        a, b = places.spans[start][0], places.spans[end - 1][1]
        if word in MARKS:
            tokens.append(Token(start=a, end=b, text=text[a:b], kind="punct"))
        else:
            tokens.append(Token(start=a, end=b, text=text[a:b], kind="word"))
            line.append(Word(index=len(line), start=a, end=b, text=sa(word), surface=text[a:b], analyses=_analyses(word)))
        if word in STOPS and line:
            sentences.append(_sentence(line))
            line = []
    if line:
        sentences.append(_sentence(line))
    return Reading(text=text, script=script, tokens=tokens, sentences=sentences)


def _analyses(word: str) -> list[Analysis]:
    """The dictionary's scores say how common a form is; the reader also looks at the words around it, so its scores lie
    further apart. The cube imitates that."""
    if word in WITHOUT_AUGMENT:
        root, person, number = WITHOUT_AUGMENT[word]
        entry = dictionary.get(root)
        features = Features(pos="v", lakara="lun", person=person, number=number, voice="active", pada="P")
        return [Analysis(lemma=entry.lemma, entry_id=root, features=features, verb=entry.verb, score=1.0)]
    found = [a.model_copy(update={"score": a.score ** 3}) for a in dictionary.lookup_form(word)]
    little = [e for e in dictionary.by_lemma(word, "ind") or _ending_in_s(word) if e.level]
    if not little or any(a.features.pos == "pron" for a in found):
        return found
    first = Analysis(lemma=little[0].lemma, entry_id=little[0].id, features=Features(pos="ind"), score=1.0)
    rest = [a.model_copy(update={"score": a.score / 6}) for a in found if a.features.pos != "ind"]
    return [first, *rest]                                    # the reader's own proportion for SIGram


def _ending_in_s(word: str):
    """tataH is listed as tatas."""
    return dictionary.by_lemma(word[:-1] + "s", "ind") if word.endswith("H") else []


def _sentence(line: list[Word]) -> Sentence:
    return Sentence(start=line[0].start, end=line[-1].end, words=line, score=1.0, certain=True)

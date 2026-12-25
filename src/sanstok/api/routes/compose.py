"""The Write screen: checking, reading word by word, what to add, changing and building sentences.

None of it answers while a timed piece is running ("Alone"): the three numbers must show what the person can do without help.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Query

from ...contracts import Advice, Built, Change, CheckResult, Progress, Reading, Suggestion, sa
from ..alone import refuse_help
from ..describing import word_by_word
from ..errors import invalid
from ..learner import learner, style_in_use
from ..parts import language, part
from ..shapes import (
    AdviceRequest, ApplyChangeRequest, BuildRequest, CheckRequest, InsertRequest, MistakeRequest, ReadRequest, SentenceRequest, TypedReading, WordByWord,
)
from ..typed import meant
from . import router

api = router("write")
text, reader, checker, composer, learn = map(part, ("text", "reader", "checker", "composer", "learn"))
helping = [Depends(refuse_help)]


@api.get("/text/readings")
@language("text", better_with=("dictionary", "learn"))
def typed_readings(q: Annotated[str, Query(min_length=1, max_length=2000)]) -> TypedReading:
    """What was meant by Latin letters: "namaste" -> the possible Sanskrit spellings, best first, to pick from.
    Text in a script that leaves no doubt gives exactly one reading."""
    script = text.detect(q)
    found = meant(q) if script == "plain" else [text.to_slp1(q, script)]
    return TypedReading(script=script, readings=[sa(s) for s in found])


@api.post("/check", dependencies=helping)
@language("checker", better_with=("learn",))
def check_text(asked: CheckRequest) -> CheckResult:
    """Check a text like a compiler. Positions count code points of the text as sent. Four levels of mark: `error`, `check`
    (unusual or disputed), `suggestion`, `unknown` (a word we do not know; never a mistake)."""
    return checker.check(asked.text, style=style_in_use(asked.style), level=asked.level)


@api.post("/read", dependencies=helping)
@language("reader")
def read_text(asked: ReadRequest) -> Reading:
    """Sentences, words and every analysis, sandhi undone. For showing it to a person, /read/words is easier."""
    return reader.read(asked.text, asked.script)


@api.post("/read/words", dependencies=helping)
@language("reader")
def read_words(asked: ReadRequest) -> WordByWord:
    """Word by word: base word, form and meaning in both languages. `readings` holds the likeliest first; when `certain` is
    false, let the person pick."""
    return word_by_word(reader.read(asked.text, asked.script))


@api.post("/compose/advice", dependencies=helping)
@language("composer", better_with=("learn",))
def advise(asked: AdviceRequest) -> Advice:
    """What can I add? The places of the sentence around the cursor as questions, filled or open, and words with their exact form."""
    _inside(asked.text, asked.cursor)
    return composer.advise(asked.text, asked.cursor, style_in_use(asked.style))


@api.post("/compose/insert", dependencies=helping)
@language("composer", better_with=("learn",))
def insert_form(asked: InsertRequest) -> Suggestion:
    """Put this in my sentence: the chosen form of a word at the cursor, in the script and joining style of the text."""
    _inside(asked.text, asked.cursor)
    return composer.insert_form(asked.text, asked.cursor, asked.entry_id, asked.features, style_in_use(asked.style))


@api.post("/compose/changes", dependencies=helping)
@language("composer", better_with=("learn",))
def list_changes(asked: SentenceRequest) -> list[Change]:
    """Every one-click change this sentence allows, each with its result and why each word changed. Two short sentences are
    offered as one. An empty list means that no change is certain."""
    return composer.changes(asked.sentence, style_in_use(asked.style))


@api.post("/compose/changes/apply", dependencies=helping)
@language("composer", better_with=("learn",))
def apply_change(asked: ApplyChangeRequest) -> Change:
    """One change by its id. Give the same `style` as to /compose/changes, or the two results can differ."""
    return composer.apply_change(asked.sentence, asked.change_id, style_in_use(asked.style))


@api.post("/compose/build", dependencies=helping)
@language("composer", better_with=("learn",))
def build_sentence(asked: BuildRequest) -> Built:
    """From a meaning to a sentence, with a reason for each word. Set `helped` on the piece if the person uses it."""
    return composer.build(asked.spec, style_in_use(asked.style))


@api.post("/mistakes")
@language("learn")
def record_mistake(asked: MistakeRequest) -> Progress:
    """Remember a mistake for practice: send the mark back as /check gave it, once the person has opened it or used its fix."""
    with learner:
        learn.record_mistake(asked.diagnostic, asked.sentence)
        return learn.progress()


def _inside(written: str, cursor: int) -> None:
    if cursor > len(written):
        raise invalid("request.invalid", "कर्सर पाठ के बाहर है। जगह यूनिकोड अक्षर-संख्या में गिनी जाती है।",
                      "The cursor is outside the text. Positions count Unicode code points.", ["cursor"])

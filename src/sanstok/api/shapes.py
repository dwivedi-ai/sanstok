"""Shapes that only the API has: answers that join the work of several modules, and what a request holds."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StringConstraints

from ..contracts import (
    Bi, Diagnostic, Entry, Family, Features, Graded, Lang, Model, PieceKind, Progress, RuleRef, Sa, Script,
    SentenceSpec, Style,
)

MAX_TEXT = 20_000                                  # characters to read or check at once: about ten pages
MAX_SENTENCE = 2_000

EntryId = Annotated[str, StringConstraints(min_length=1, max_length=120, pattern=r"^[A-Za-z0-9'.~_-]+$")]
Text = Annotated[str, StringConstraints(max_length=MAX_TEXT)]
OneSentence = Annotated[str, StringConstraints(max_length=MAX_SENTENCE)]
Short = Annotated[str, StringConstraints(max_length=300)]
Id = Annotated[str, StringConstraints(min_length=1, max_length=200)]


# ------------------------------------------------------------------ words

class WordBrief(Model):
    """A word in one line: for lists, for links to related words, for the word-by-word view."""
    id: str
    lemma: Sa
    kind: Bi                                       # masculine noun, verb ...
    meaning: Bi                                    # the first meaning; `hi` holds the English when `hindi_missing`
    hindi_missing: bool = False
    reviewed: bool = False                         # by a person who knows Sanskrit
    level: int | None = None
    rank: int | None = None


class FoundForm(Model):
    """One thing a clicked word can be."""
    features: Features
    form: Bi                                       # the features in words
    word: WordBrief | None                         # None when the word is not in the dictionary
    lemma: Sa
    sure: bool                                     # False for a guess


class WordPanel(Model):
    """Everything the word panel shows when it opens."""
    entry: Entry
    kind: Bi
    hindi_missing: bool                            # no meaning has Hindi yet
    family: Family                                 # the buttons a beginner needs; without tables
    more: bool                                     # there are more buttons: ask for the family with upto=5
    in_practice: bool                              # it is already among the cards to practise


class CorpusLine(Model):
    """A line from an old text. It has no translation."""
    text: Sa
    hits: list[tuple[int, int]]                    # where the word stands in text.slp1
    work: Bi
    author: Bi | None
    location: str
    prose: bool
    source: str                                    # id for /sources


class Browsed(Model):
    words: list[WordBrief]
    more: bool                                     # ask again with a larger offset


class Topic(Model):
    id: str
    title: Bi
    words: int


class TypedReading(Model):
    """What a text typed in any script may mean, best first."""
    script: Script
    readings: list[Sa]


# ------------------------------------------------------------------ word by word

class LineWord(Model):
    index: int
    start: int
    end: int
    surface: str                                   # as written, joined to its neighbour
    text: Sa                                       # as it stands alone
    base: Sa | None                                # the dictionary word; None when unknown
    word: WordBrief | None
    form: Bi | None                                # the form in words
    features: Features | None
    members: list[Sa] = []                         # of a compound
    joined_by: list[RuleRef] = []                  # rules that joined it to the next word
    sure: bool                                     # False for an unknown word or a guess
    others: list[FoundForm] = []                   # what else this word can be


class LineReading(Model):
    words: list[LineWord]


class LineSentence(Model):
    start: int
    end: int
    text: str
    certain: bool                                  # False: another reading is nearly as good, let the person pick
    readings: list[LineReading]                    # the first is the likeliest


class WordByWord(Model):
    text: str
    script: Script
    sentences: list[LineSentence]


# ------------------------------------------------------------------ requests about a text

class ReadRequest(Model):
    text: Text
    script: Script | None = None


class Styled(Model):
    """`style`: the person's usual way of joining words, used where the text does not show it. Left out: as in the settings."""
    style: Style | None = None


class CheckRequest(Styled):
    text: Text
    level: int | None = Field(default=None, ge=1, le=5)


class AdviceRequest(Styled):
    text: Text
    cursor: int = Field(ge=0)                      # in code points


class InsertRequest(Styled):
    text: Text
    cursor: int = Field(ge=0)
    entry_id: EntryId
    features: Features


class SentenceRequest(Styled):
    sentence: OneSentence


class ApplyChangeRequest(SentenceRequest):
    change_id: Id


class BuildRequest(Styled):
    spec: SentenceSpec


class ExplainRequest(Model):
    features: Features
    text: Short = ""                               # SLP1 of the form that was clicked, when a box holds several


class DescribeRequest(Model):
    features: list[Features] = Field(max_length=300)


# ------------------------------------------------------------------ learning

class LessonCard(Model):
    """A lesson on the course map."""
    id: str
    title: Bi
    goal: Bi
    minutes: int
    skills: list[str]
    words: int
    state: Literal["done", "next", "open", "coming"]     # coming: it is not written yet


class Stage(Model):
    id: Literal["A", "B", "C", "D", "E"]
    title: Bi
    goal: Bi
    done: int
    lessons: list[LessonCard]


class Course(Model):
    next_lesson: str | None
    stages: list[Stage]


Answer = str | list[str | int]


class GradeRequest(Model):
    exercise_id: Id
    answer: Answer
    lang: Lang = "hi"                              # the language of a meaning the learner typed
    help: int = Field(default=0, ge=0, le=20)      # how many hints were opened
    record: bool = True                            # False: only look, do not count it


class SettleRequest(Model):
    """After "we cannot tell": the learner compared the answers and decides."""
    exercise_id: Id
    graded: Graded
    same: bool
    help: int = Field(default=0, ge=0, le=20)


Outcome = Literal["right", "nearly", "not_yet", "you_decide", "saved"]


class GradeResult(Model):
    graded: Graded
    outcome: Outcome                               # you_decide: show both and ask; then send the decision to .../settle
    recorded: bool


class SkillTopic(Model):
    id: str
    title: Bi
    strength: float | None                         # None: not practised yet
    seen: int
    fresh: bool                                    # new exercises can be made; otherwise those of the lessons come again


class PlacementAnswer(Model):
    item_id: Id
    answer: Answer
    lang: Lang = "hi"


class PlacementResults(Model):
    results: dict[str, bool] = Field(max_length=200)     # item id -> right or not
    level: int | None = Field(default=None, ge=0, le=10)  # which of Placement.levels the learner chose


class StartAt(Model):
    lesson: Id


class StartHere(Model):
    lesson: str
    reason: Bi


class ReviewAnswer(Model):
    exercise_id: Id
    answer: Answer
    lang: Lang = "hi"
    help: int = Field(default=0, ge=0, le=20)


class MistakeRequest(Model):
    """A mark of the checker that the person has looked at: it comes back later as practice."""
    diagnostic: Diagnostic                         # as /check gave it
    sentence: OneSentence                          # the sentence it stands in


# ------------------------------------------------------------------ writing

class NewPiece(Model):
    kind: PieceKind = "journal"
    title: Short = ""
    text: str = ""
    author: Short = ""
    place: Short = ""
    audience: Short = ""
    purpose: str = Field(default="", max_length=2000)


class PieceCard(Model):
    """A piece in a list."""
    id: str
    kind: PieceKind
    title: str
    start: str                                     # the first words
    status: Literal["draft", "finished"]
    created: str
    updated: str
    words: int
    version: int
    where: Literal["pieces", "trash"] = "pieces"


class Readiness(Model):
    """One line of the page "finish and preserve"."""
    field: str                                     # of Piece
    title: Bi
    why: Bi
    filled: bool
    needed: bool                                   # without it the piece cannot be finished


class FinishRequest(Model):
    licence: Short | None = None                   # None leaves it as it is; "" means none was chosen


class ExportRequest(Model):
    folder: str = Field(default="", max_length=1000)     # empty: the usual place inside the person's folder


class Exported(Model):
    folder: str
    files: list[str]
    damaged: list[str]                             # empty when all is well
    without_pdf: Bi | None                         # why there is no PDF
    keep_copies: Bi


class Preview(Model):
    html: str                                      # the whole page; show it in a frame with an empty `sandbox`
    left_out: list[Bi]


class NewSample(Model):
    title: Short = ""
    minutes: int = Field(default=15, ge=1, le=120)


class EndSample(Model):
    text: str | None = None                        # the final text, if it has not been saved yet


# ------------------------------------------------------------------ the rest

class NextStep(Model):
    kind: Literal["first_start", "sample_running", "review", "lesson", "write"]
    title: Bi
    say: Bi
    target: str | None = None                      # id of the lesson or piece


class Home(Model):
    next_step: NextStep
    progress: Progress
    continue_piece: PieceCard | None
    due: int
    sample_due: bool                               # two weeks have passed since the last timed piece
    last_sample: str | None                        # when it was written


class SourceCard(Model):
    id: str
    module: str                                    # the file in content/sources it stands in
    label: str
    url: str
    licence: str



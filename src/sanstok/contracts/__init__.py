"""Shared data shapes. Every module takes and returns these, and the HTTP API serves them as JSON.

Rules for this package
- Sanskrit is SLP1 inside the program. `Sa` carries Devanagari and IAST for display.
- Everything a person reads is a `Bi`: Hindi and English, both filled in.
- Offsets are Python string indexes (code points) into the text exactly as the person wrote it.
- Nothing here computes anything. Do not import other sanstok modules, except lazily in `sa()`.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

# ------------------------------------------------------------------ basics

Gender = Literal["m", "f", "n"]
Case = Literal[1, 2, 3, 4, 5, 6, 7, 8]            # nominative ... locative, 8 = vocative
Number = Literal[1, 2, 3]                         # singular, dual, plural
Person = Literal[1, 2, 3]                         # I, you, he (Western order, not Sanskrit order)
Lakara = Literal["lat", "lan", "lrt", "lot", "vidhilin", "lit", "lut", "lun", "lrn", "ashirlin"]
Pada = Literal["P", "A"]                          # parasmaipada, atmanepada
Voice = Literal["active", "passive", "impersonal"]   # kartari, karmani, bhave
Derived = Literal["", "causative", "desiderative", "intensive"]
Pos = Literal["n", "adj", "pron", "num", "v", "ind", "name", "prefix"]
Krt = Literal[
    "ta", "tavat", "at", "ana", "ya_passive", "syat", "syamana",      # participles (gata, gatavat, gacchat, labhamana, gamyamana, ...)
    "tavya", "aniya", "ya_gerundive",                                 # gerundives
    "tva", "ya_absolutive", "tum",                                    # indeclinable: having done, to do
    "ana_noun", "ti_noun", "a_noun", "tr", "aka", "in_agent",         # nouns made from verbs
]
Style = Literal["lasting", "simple", "traditional"]
Lang = Literal["hi", "en"]
Script = Literal["devanagari", "iast", "slp1", "hk", "itrans", "velthuis", "wx", "plain"]   # plain = no diacritics, ambiguous


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Bi(Model):
    """Text for the reader, in both languages."""
    hi: str
    en: str


class Sa(Model):
    """Sanskrit in the internal code and in the two scripts we show."""
    slp1: str
    deva: str
    iast: str


def sa(slp1: str) -> Sa:
    from ..text import deva, iast
    return Sa(slp1=slp1, deva=deva(slp1), iast=iast(slp1))


class Source(Model):
    """Where a fact comes from. `id` is a key in one of content/sources/*.yaml."""
    id: str
    where: str = ""                               # page, section, verse
    url: str = ""


class RuleRef(Model):
    """`id` is a key of the rule library: a sutra number such as "1.4.33", or a named rule such as "agree.adj-noun"."""
    id: str


class Example(Model):
    text: Sa
    meaning: Bi
    source: Source | None = None                  # None = composed for sanstok
    composed: bool = False


# ------------------------------------------------------------------ words and their forms

class NominalSpec(Model):
    """All the form engine needs to inflect a noun, adjective, pronoun or numeral."""
    stem: str
    pos: Literal["n", "adj", "pron", "num", "name"] = "n"
    genders: list[Gender]
    feminine: str = ""                            # feminine stem, where it is not predictable
    only_number: Number | None = None             # daara (plural only) ...
    klass: str = ""                               # set only to override the class guessed from the stem


class VerbSpec(Model):
    """All the form engine needs to conjugate a verb."""
    root: str                                     # clean root: gam, kf, sTA
    gana: int = Field(ge=1, le=10)
    prefixes: list[str] = []                      # in order: ["sam", "A"]
    upadesha: str = ""                            # Dhatupatha spelling; decides between same-looking roots
    padas: list[Pada] = []                        # allowed voices of the active; empty = ask the grammar
    derived: Derived = ""


class Features(Model):
    """What a form is. Fields that do not apply stay None."""
    pos: Pos
    gender: Gender | None = None
    case: Case | None = None
    number: Number | None = None
    person: Person | None = None
    lakara: Lakara | None = None
    pada: Pada | None = None
    voice: Voice | None = None
    krt: Krt | None = None
    derived: Derived = ""
    degree: Literal["", "comparative", "superlative"] = ""


class Form(Model):
    text: Sa
    features: Features
    status: Literal["usual", "permitted", "rare", "vedic"] = "usual"
    attested: int | None = None                   # times this form with this meaning occurs in the corpus; None = not looked up
    rules: list[RuleRef] = []
    note: Bi | None = None


class Cell(Model):
    """One box of a table. Several forms may be correct; the usual one comes first. Empty = the form does not exist."""
    features: Features
    label: Bi
    forms: list[Form]


class Table(Model):
    """A table ready to draw: rows x columns of cells."""
    id: str                                       # "m" for a masculine declension, "lat.P.active" for a tense
    title: Bi
    explain: Bi                                   # one or two plain sentences: what this table is for
    rows: list[Bi]
    columns: list[Bi]
    cells: list[list[Cell]]                       # cells[row][column]


class Transformation(Model):
    """One thing a word can become: 'past', 'having done', 'cause to do', 'feminine', 'more ...'."""
    id: str                                       # stable key: "lan", "ta", "causative", "feminine", "comparative"
    group: Literal["tense", "voice", "participle", "indeclinable", "noun", "derived", "gender", "degree", "case"]
    title: Bi
    explain: Bi
    sample: Form                                  # the form shown on the button
    level: int = Field(ge=1, le=5)                # stage A..E at which a learner needs it
    table: str | None = None                      # id of the table it opens, if any


class Family(Model):
    """Everything one word can become, in one object. This is the one-click view."""
    entry_id: str
    lemma: Sa
    transformations: list[Transformation]
    tables: list[Table]


class DerivationStep(Model):
    rule: RuleRef | None
    before: Sa
    after: Sa
    say: Bi                                       # what happened, in plain words


class Derivation(Model):
    form: Form
    parts: list[tuple[Sa, Bi]]                    # building blocks: gam "go", ti "he, she, it"
    simple: Bi                                    # one-sentence version for a beginner
    steps: list[DerivationStep]


# ------------------------------------------------------------------ dictionary

class Frame(Model):
    """A participant a word calls for, and the case that shows it."""
    role: Literal["agent", "object", "instrument", "recipient", "source", "place", "relation", "content", "companion", "other"]
    cases: list[Case]                             # preferred first
    question: Bi                                  # कौन? / who?
    required: bool = False
    status: Literal["rule", "attested", "disputed"] = "rule"
    voice: Voice | None = None                    # set when the frame holds in this voice only: virudhyate + 3
    note: Bi | None = None


class Sense(Model):
    id: str
    en: str
    hi: str = ""                                  # empty when nobody has written one yet
    hi_by: Literal["", "source", "sanstok"] = ""  # who wrote the Hindi
    usage: Literal["", "classical", "modern", "vedic", "disputed", "technical"] = ""
    note: Bi | None = None                        # a warning or a hint on use
    case_note: Bi | None = None                   # which cases it takes, in plain words, for the reader
    frames: list[Frame] = []                      # the same for the checker, where the rule library has it
    examples: list[Example] = []
    source: Source
    reviewed: bool = False                        # by a person who knows Sanskrit


class Near(Model):
    """A word close in meaning, and how it differs, so that a writer can choose."""
    entry_id: str
    difference: Bi | None = None


class Entry(Model):
    """A dictionary word. `id` is "<slp1>.<pos>", for verbs "<prefix->...<root>.v<gana>"; a repeat adds ".2":
    deva.n, mahat.adj, gam.v1, A-gam.v1, hari.n.2"""
    id: str
    lemma: Sa
    pos: Pos
    nominal: NominalSpec | None = None
    verb: VerbSpec | None = None
    senses: list[Sense]
    count: int = 0                                # occurrences in the corpus
    rank: int | None = None                       # 1 = the commonest word
    level: int | None = None                      # 1..5, when a learner should meet it
    false_friend: Bi | None = None                # how the Hindi word misleads
    synonyms: list[str] = []                      # entry ids
    near: list[Near] = []                         # the ones whose difference has been explained
    topics: list[str] = []                        # "family", "nature" ..., for browsing
    related: list[str] = []                       # entry ids: same root, prefix verbs, derived nouns
    parts: list[str] = []                         # entry ids of members, for compounds


class Hit(Model):
    entry: Entry
    matched: Literal["lemma", "form", "english", "hindi", "prefix", "fuzzy"]
    form: Form | None = None                      # when an inflected form was typed
    score: float


class SearchResult(Model):
    query: str
    read_as: list[Sa]                             # how a query in Latin letters was understood
    hits: list[Hit]


# ------------------------------------------------------------------ reading (tokenizer and analyser)

class Token(Model):
    """A piece of the text as written. All tokens joined give back the text exactly."""
    start: int
    end: int
    text: str
    kind: Literal["word", "space", "punct", "digit", "other"]


class Analysis(Model):
    lemma: Sa
    entry_id: str | None                          # None when the word is not in the dictionary
    features: Features
    verb: VerbSpec | None = None                  # for finite verbs, participles and the like
    members: list[Sa] = []                        # earlier members of a compound
    score: float = 0.0
    source: Literal["forms", "kosha", "library", "guess"] = "forms"


class Word(Model):
    """One Sanskrit word found in the text, sandhi undone."""
    index: int
    start: int                                    # where it sits in the text; joined neighbours may overlap by one letter
    end: int
    text: Sa                                      # as it stands alone: रामः even if the text has रामो
    surface: str                                  # as written
    analyses: list[Analysis]                      # best first; empty = unknown word
    chosen: int = 0
    sandhi: list[RuleRef] = []                    # rules that joined it to the next word


class Sentence(Model):
    start: int
    end: int
    words: list[Word]
    score: float
    alternatives: list[list[Word]] = []           # other complete readings, best first
    certain: bool                                 # False when another reading is nearly as good


class Reading(Model):
    text: str
    script: Script
    tokens: list[Token]
    sentences: list[Sentence]


# ------------------------------------------------------------------ checking (the compiler)

Level = Literal["error", "check", "suggestion", "unknown"]


class Edit(Model):
    start: int
    end: int
    text: str                                     # in the script the person used


class Fix(Model):
    label: Bi
    edits: list[Edit]
    result: str                                   # the whole sentence after the edits


class Diagnostic(Model):
    code: str                                     # "case.verb-frame", "agree.adj-noun", "form.unknown" ...
    level: Level
    start: int
    end: int
    related: list[tuple[int, int]] = []           # other places involved
    title: Bi
    hints: list[Bi]                               # small steps toward the answer, never the answer itself
    explain: Bi                                   # the rule and why
    rules: list[RuleRef]
    fixes: list[Fix] = []
    example: Example | None = None
    confidence: float = Field(ge=0, le=1)


class Score(Model):
    """The three numbers a writer follows."""
    words: int
    clauses: int
    accuracy: float                               # mean clause mark, 1.00 / 0.80 / 0.50 / 0.10
    distinct_words: int
    range: dict[str, int]                         # cases, tenses, participles ... used


class CheckResult(Model):
    reading: Reading
    diagnostics: list[Diagnostic]
    ok: bool                                      # no errors
    understood: float                             # share of words that could be analysed
    summary: Bi
    score: Score


# ------------------------------------------------------------------ composing (what to add)

class Slot(Model):
    """A place in the sentence that can be filled: who? what? where? with what?"""
    role: str
    question: Bi
    cases: list[Case]
    required: bool
    filled_by: int | None = None                  # word index


class Suggestion(Model):
    """Something to add or change, with the exact form."""
    text: Sa
    entry_id: str | None
    features: Features
    why: Bi
    edits: list[Edit]
    result: str


class Advice(Model):
    slots: list[Slot]
    suggestions: list[Suggestion]


class Change(Model):
    """A one-click change to a sentence: past, plural, passive, negative, question ..."""
    id: str
    title: Bi
    result: Sa
    changed: list[tuple[Sa, Sa, Bi]]              # old word, new word, why it had to change


class Part(Model):
    """A participant in a sentence to be built."""
    role: str
    entry_id: str
    number: Number = 1
    adjectives: list[str] = []                    # entry ids
    case: Case | None = None                      # to override the frame


class SentenceSpec(Model):
    """A meaning, to be turned into a sentence: the compiler's input."""
    verb: str                                     # entry id
    lakara: Lakara = "lat"
    voice: Voice = "active"
    krt: Krt | None = None                        # gatavaan instead of agacchat
    person: Person = 3
    parts: list[Part] = []
    adverbs: list[str] = []                       # entry ids
    negative: bool = False
    question: bool = False


class Built(Model):
    text: Sa
    words: list[Form]
    why: list[Bi]                                 # one line per word


# ------------------------------------------------------------------ library

class RuleCard(Model):
    id: str
    title: Bi
    say: Bi                                       # plain words, for someone who knows no grammar
    detail: Bi | None = None
    sutra: Sa | None = None
    examples: list[Example] = []
    wrong: list[Example] = []
    sources: list[Source]
    level: int = Field(ge=1, le=5)
    disputed: Bi | None = None                    # when authorities disagree: both views
    see: list[str] = []


# ------------------------------------------------------------------ learning

StepKind = Literal["explain", "example", "table", "exercise", "read", "write", "rule"]
ExerciseKind = Literal["choose", "match", "order", "type_form", "fill", "to_sanskrit", "from_sanskrit", "fix", "free_write", "letter"]


class Exercise(Model):
    id: str
    kind: ExerciseKind
    prompt: Bi
    show: Sa | None = None
    options: list[str] = []                       # choose, match (left|right pairs), order (shuffled words)
    answers: list[str] = []                       # accepted answers in SLP1, or option indexes; empty for free_write
    hints: list[Bi] = []
    explain: Bi | None = None
    skills: list[str]                             # "case.4", "tense.lat", "script", "word:gam.v1"
    source: Source | None = None


class Step(Model):
    kind: StepKind
    text: Bi | None = None                        # markdown
    example: Example | None = None
    table: dict[str, Any] | None = None           # {"entry": "deva.n", "table": "m", "only": {"case": [1, 2]}}
    exercise: Exercise | None = None
    passage: str | None = None                    # id in the library
    rule: str | None = None                       # id in the library


class Lesson(Model):
    id: str                                       # "A03"
    stage: Literal["A", "B", "C", "D", "E"]
    order: int
    title: Bi
    goal: Bi                                      # what you can do after it
    minutes: int
    needs: list[str] = []                         # lesson ids
    words: list[str] = []                         # entry ids taught here
    skills: list[str] = []
    steps: list[Step]


class Graded(Model):
    correct: bool
    close: bool = False                           # right idea, small slip
    # also = right though not on our list; other = right, but not the form being practised; unsure = the learner decides
    verdict: Literal["", "right", "also", "other", "close", "unsure", "wrong", "empty", "unchecked"] = ""
    message: Bi
    expected: list[Sa] = []
    diagnostics: list[Diagnostic] = []


class Card(Model):
    """Something to recall at growing intervals."""
    id: str
    exercise: Exercise
    due: str                                      # ISO date
    interval_days: float
    ease: float
    lapses: int
    origin: Literal["lesson", "mistake", "word"]


class Skill(Model):
    id: str
    title: Bi
    strength: float = Field(ge=0, le=1)
    seen: int
    last: str | None = None


class Progress(Model):
    stage: Literal["A", "B", "C", "D", "E"]
    lessons_done: list[str]
    next_lesson: str | None
    due: int
    words_known: int
    skills: list[Skill]
    samples: list[dict[str, Any]]                 # timed pieces: date, words per minute, accuracy, range


# ------------------------------------------------------------------ writing

PieceKind = Literal["journal", "letter", "story", "essay", "speech", "memoir", "teaching", "verse", "sample"]


class Gloss(Model):
    word: Sa
    meaning: Bi


class Piece(Model):
    id: str                                       # folder name: 2026-12-24-mama-balyam
    kind: PieceKind
    title: str
    text: str
    created: str
    updated: str
    author: str = ""
    place: str = ""
    audience: str = ""                            # for whom
    purpose: str = ""                             # about what, and why
    vikrama_date: str = ""                        # as the writer states it; never computed
    translation_hi: str = ""
    translation_en: str = ""
    explanation: str = ""                         # the author's own commentary
    glosses: list[Gloss] = []
    licence: str = ""                             # empty until the writer chooses one
    status: Literal["draft", "finished"] = "draft"
    helped: bool = False                          # True if any of it was drafted by the program
    version: int = 1

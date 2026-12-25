"""The literary half of the library: what good Sanskrit sounds like, and how to borrow it.

Idioms, maxims, sayings, glossed passages, sentence patterns, and the cards for revising a finished piece.
The words live in content/library/*.yaml (its README explains the notation); this module reads them and searches them.

`check` on every item says how far its wording can be trusted:
- "checked": these words were found at this place in the open edition that `source.url` points to
- "unchecked": they were not; `note` or the correction says what is known
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from typing import Any, Iterable, Literal, TypeVar
from urllib.parse import quote

import yaml
from pydantic import Field

from ..contracts import Bi, Example, Features, Model, PieceKind, Sa, Source
from ..paths import content_dir
from ..text import iast, to_slp1

Check = Literal["checked", "unchecked"]
Readers = Literal["wide", "learned"]          # wide = clear to a Hindi reader with school Sanskrit; learned = add a gloss


# ------------------------------------------------------------------ shapes

class Idiom(Model):
    """A set phrase: a noun and the verb that belongs to it, or a fixed turn of speech."""
    id: str
    phrase: Sa                                 # verbs in the dictionary form, as in the old lists: धैर्यमवलम्ब्
    present: Sa | None = None                  # the same with "he/she does it now": धैर्यम् अवलम्बते
    literal: Bi
    meaning: Bi
    use: Bi                                    # when, and which case goes with it
    example: Example
    hindi: str = ""                            # the nearest Hindi idiom, where there is one
    readers: Readers
    tags: list[str]
    check: Check
    note: Bi | None = None


class Maxim(Model):
    """A nyaya: a proverb-like picture that settles a point. Insert it with -न्यायेन, or quote the line."""
    id: str
    text: Sa
    literal: Bi
    meaning: Bi                                # the picture or the story, and its point
    use: Bi
    example: Example | None = None             # seen in an old text
    hindi: str = ""
    readers: Readers
    tags: list[str]
    source: Source
    check: Check                               # of the example, or of the maxim itself when there is none
    note: Bi | None = None


class Correction(Model):
    """What people get wrong about a popular saying."""
    verdict: Literal["real", "misattributed", "altered", "untraced"]
    belief: Bi
    facts: Bi
    instead: Example | None = None             # a line with a sure source that says the same


class Saying(Model):
    """A line worth quoting. With `correction`, a line that is often misquoted or credited to the wrong book."""
    id: str
    text: Sa
    literal: Bi
    meaning: Bi
    use: Bi
    speaker: Bi | None = None                  # who says it in the story: check that the speaker suits you
    hindi: str = ""
    readers: Readers
    tags: list[str]
    source: Source | None = None               # None = no old source was found
    check: Check
    note: Bi | None = None
    correction: Correction | None = None


class GlossWord(Model):
    """One word of a passage."""
    at: str                                    # the written chunk that holds it; joined words share a chunk
    word: Sa                                   # as it stands alone
    lemma: Sa                                  # dictionary form; for verbs the root, with its prefixes
    features: Features
    form: Bi                                   # `features` in words
    parts: list[Sa] = []                       # members, for a compound
    meaning: Bi


class Passage(Model):
    id: str
    level: int = Field(ge=1, le=5)
    kind: Literal["reader", "model"]           # reader = graded reading; model = a piece to imitate
    title: Bi
    text: Sa
    words: list[GlossWord]
    translation: Bi
    works: list[Bi]                            # what makes it work
    exercise: Bi
    author: Bi
    work: Bi
    location: str = ""
    composed: bool = False                     # written for sanstok
    tags: list[str]
    source: Source | None = None
    check: Check
    note: Bi | None = None


class Pattern(Model):
    """A sentence frame from a great writer, to fill with your own content."""
    id: str
    level: int = Field(ge=1, le=5)
    title: Bi
    frame: Sa                                  # the fixed words, with … for yours
    how: Bi
    use: Bi
    example: Example
    try_it: Bi
    passage: str = ""                          # id of a passage that shows it
    tags: list[str]
    check: Check


class Fault(Model):
    """One of the ten faults that do most damage, as a question to ask of a sentence."""
    id: str
    order: int
    question: Bi
    weak: Example
    why: Bi
    better: Example | None = None
    check: Check


class Figure(Model):
    """One of the eight figures of speech to learn first."""
    id: str
    order: int
    name: Sa
    does: Bi
    how: Bi
    example: Example
    try_it: Bi
    check: Check


class EditingStep(Model):
    """One step in revising a finished piece."""
    id: str
    order: int
    ask: Bi
    do: Bi
    kinds: list[PieceKind] = []                # empty = every kind of piece


# ------------------------------------------------------------------ reading the files

_Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _read(name: str) -> Any:
    return yaml.load((content_dir() / "library" / name).read_text(encoding="utf-8"), _Loader)


def _sa(deva: str) -> Sa:
    slp1 = to_slp1(deva, "devanagari")
    return Sa(slp1=slp1, deva=deva, iast=iast(slp1))


def _bi(value: dict[str, str] | None) -> Bi | None:
    return None if value is None else Bi(**value)


def _source(value: dict[str, str] | None) -> Source | None:
    if value is None:
        return None
    return Source(id=value["id"], where=str(value.get("where", "")), url=quote(value.get("url", ""), safe=":/?&=#%()!,"))


def _example(value: dict[str, Any] | None) -> Example | None:
    if value is None:
        return None
    return Example(text=_sa(value["sa"]), meaning=Bi(hi=value["hi"], en=value["en"]),
                   source=_source(value.get("source")), composed=value.get("composed", False))


# How each field of the YAML becomes a contract object; every other field is taken as it stands.
_CONVERT = {
    **dict.fromkeys(("phrase", "present", "text", "frame", "name", "word", "lemma"), _sa),
    **dict.fromkeys(("example", "weak", "better", "instead"), _example),
    "source": _source,
}

T = TypeVar("T", bound=Model)


def _build(model: type[T], item: dict[str, Any]) -> T:
    return model(**{key: _CONVERT[key](value) if key in _CONVERT else value for key, value in item.items()})


@lru_cache(maxsize=None)
def _items(model: type[T], name: str) -> tuple[T, ...]:
    return tuple(_build(model, item) for item in _read(name))


@lru_cache(maxsize=None)
def _sayings() -> tuple[Saying, ...]:
    quoted = _read("sayings.yaml")
    for item in _read("misquoted.yaml"):
        quoted.append({**item, "correction": _build(Correction, item["correction"])})
    return tuple(_build(Saying, item) for item in quoted)


# ------------------------------------------------------------------ the grammar of a glossed word

_CASES = (("प्रथमा", "nominative"), ("द्वितीया", "accusative"), ("तृतीया", "instrumental"), ("चतुर्थी", "dative"),
          ("पंचमी", "ablative"), ("षष्ठी", "genitive"), ("सप्तमी", "locative"), ("संबोधन", "vocative"))
_NUMBERS = (("एकवचन", "singular"), ("द्विवचन", "dual"), ("बहुवचन", "plural"))
_GENDERS = {"m": ("पुंलिंग", "masculine"), "f": ("स्त्रीलिंग", "feminine"), "n": ("नपुंसकलिंग", "neuter")}
_PERSONS = (("उत्तम पुरुष (मैं, हम)", "I / we"), ("मध्यम पुरुष (तुम)", "you"), ("प्रथम पुरुष (वह, वे)", "he, she, it / they"))
_LAKARAS = {
    "lat": ("लट् (वर्तमान)", "present"), "lan": ("लङ् (भूत)", "past"), "lrt": ("लृट् (भविष्य)", "future"),
    "lot": ("लोट् (आज्ञा, प्रार्थना)", "command or wish"), "vidhilin": ("विधिलिङ् (चाहिए, हो सकता है)", "should, might"),
    "lit": ("लिट् (पुरानी कथा का भूत)", "past of old story-telling"), "lut": ("लुट् (दूर का भविष्य)", "distant future"),
    "lun": ("लुङ् (भूत)", "past (aorist)"), "lrn": ("लृङ् (ऐसा होता तो)", "would have"),
    "ashirlin": ("आशीर्लिङ् (आशीर्वाद)", "blessing"),
}
_KRTS = {
    "ta": ("-त: किया हुआ, हो चुका", "-ta: done, or having happened"),
    "tavat": ("-तवत्: जो कर चुका", "-tavat: one who has done"),
    "at": ("-अत्: करता हुआ", "-at: doing"), "ana": ("-मान: करता हुआ", "-māna: doing"),
    "ya_passive": ("-यमान: किया जाता हुआ", "-yamāna: being done"),
    "syat": ("-स्यत्: करने जा रहा", "-syat: about to do"), "syamana": ("-स्यमान: करने जा रहा", "-syamāna: about to do"),
    "tavya": ("-तव्य: करना चाहिए", "-tavya: to be done"), "aniya": ("-अनीय: करने योग्य", "-anīya: to be done"),
    "ya_gerundive": ("-य: करने योग्य", "-ya: to be done"),
    "tva": ("-त्वा: करके", "-tvā: having done"), "ya_absolutive": ("-य: करके (उपसर्ग के साथ)", "-ya: having done (after a prefix)"),
    "tum": ("-तुम्: करने के लिए", "-tum: to do"),
    "ana_noun": ("-अन: करना, काम का नाम", "-ana: the doing"), "ti_noun": ("-ति: करना, काम का नाम", "-ti: the doing"),
    "a_noun": ("-अ: काम का नाम", "-a: the doing"), "tr": ("-तृ: करने वाला", "-tṛ: one who does"),
    "aka": ("-अक: करने वाला", "-aka: one who does"), "in_agent": ("-इन्: करने वाला", "-in: one who does"),
}
_DERIVED = {"causative": ("णिजन्त (करवाना)", "causative"), "desiderative": ("सन्नन्त (करना चाहना)", "desiderative"),
            "intensive": ("यङन्त (बार-बार करना)", "intensive")}
_DEGREES = {"comparative": ("तुलना", "comparative"), "superlative": ("सबसे बढ़कर", "superlative")}
_VOICES = {"passive": ("कर्मवाच्य (किया जाता है)", "passive"), "impersonal": ("भाववाच्य", "impersonal")}
_SHORT = {"pass": ("voice", "passive"), "imp": ("voice", "impersonal"), "caus": ("derived", "causative"),
          "des": ("derived", "desiderative"), "int": ("derived", "intensive"), "comp": ("degree", "comparative"),
          "sup": ("degree", "superlative"), "P": ("pada", "P"), "A": ("pada", "A")}


def parse_form(code: str) -> Features:
    """The short notation of the passage files.

    n.m.1.1 = noun, masculine, case 1, number 1; pron.-.6.1 = pronoun without gender; ind = unchanging word;
    v.lat.3.1 = verb, tense, person, number; v.ta.m.1.1 = participle; v.tva = having done. After these may stand
    pass, imp (voice), caus, des, int (derived verb), comp, sup (degree), P, A (pada).
    """
    pos, *rest = code.split(".")
    found: dict[str, Any] = {"pos": pos}
    while rest and rest[-1] in _SHORT:
        key, value = _SHORT[rest.pop()]
        found[key] = value
    if rest and pos == "v" and rest[0] in _LAKARAS:
        lakara, person, number = rest
        found |= {"lakara": lakara, "person": int(person), "number": int(number)}
        found.setdefault("voice", "active")
    else:
        if rest and pos == "v":
            found["krt"] = rest.pop(0)
        if rest:
            gender, case, number = rest
            found |= {"gender": None if gender == "-" else gender, "case": int(case), "number": int(number)}
    return Features(**found)


def describe_form(f: Features) -> Bi:
    """A form in words, for a reader who is learning the terms."""
    said: list[tuple[str, str]] = []
    if f.derived:
        said.append(_DERIVED[f.derived])
    if f.krt:
        said.append(_KRTS[f.krt])
    if f.lakara:
        said.append(_LAKARAS[f.lakara])
    if f.voice in _VOICES:
        said.append(_VOICES[f.voice])
    if f.person and f.number:
        said += [_PERSONS[f.person - 1], _NUMBERS[f.number - 1]]
    if f.degree:
        said.append(_DEGREES[f.degree])
    if f.gender:
        said.append(_GENDERS[f.gender])
    if f.case and f.number:
        case, number = _CASES[f.case - 1], _NUMBERS[f.number - 1]
        said.append((f"{case[0]} {number[0]}", f"{case[1]} {number[1]}"))
    return Bi(hi=", ".join(hi for hi, _ in said) or "अव्यय (बदलता नहीं)", en=", ".join(en for _, en in said) or "never changes")


def _gloss(item: dict[str, Any]) -> GlossWord:
    features = parse_form(item["form"])
    return GlossWord(at=item.get("at", item["word"]), word=_sa(item["word"]), lemma=_sa(item["lemma"]), features=features,
                     form=describe_form(features), parts=[_sa(p) for p in item.get("parts", [])],
                     meaning=Bi(hi=item["hi"], en=item["en"]))


@lru_cache(maxsize=None)
def _passages() -> tuple[Passage, ...]:
    found = []
    for path in sorted((content_dir() / "library" / "passages").glob("*.yaml")):
        for item in _read(f"passages/{path.name}"):
            found.append(_build(Passage, {**item, "words": [_gloss(w) for w in item["words"]]}))
    return tuple(sorted(found, key=lambda p: p.level))


# ------------------------------------------------------------------ searching

_LATIN_MARKS = re.compile("[\u0300-\u036f]")
_NASALS = re.compile("[ङञणनम]्(?=[क-ह])")


def _fold(text: str) -> str:
    """Forgive what a searcher leaves out: diacritics, nukta, and the choice between anusvara and a class nasal."""
    text = _LATIN_MARKS.sub("", unicodedata.normalize("NFD", text.lower())).replace("\u093c", "")
    return _NASALS.sub("ं", text)


def _strings(value: Any) -> Iterable[str]:
    if isinstance(value, Sa):
        yield value.deva
        yield value.iast
    elif isinstance(value, Bi):
        yield value.hi
        yield value.en
    elif isinstance(value, Example):
        yield from _strings(value.text)
        yield from _strings(value.meaning)
    elif isinstance(value, Correction):
        yield from _strings(value.belief)
        yield from _strings(value.instead)


@lru_cache(maxsize=None)
def _haystack(model: type[Model], id: str) -> str:
    item = next(i for i in _BY_MODEL[model]() if i.id == id)
    parts = [s for name in type(item).model_fields if name not in ("words", "note") for s in _strings(getattr(item, name))]
    return _fold(" ".join([*parts, getattr(item, "hindi", "")]))


def _matches(item: Any, q: str) -> bool:
    """Every word of the query occurs somewhere in the item, in any of its scripts and languages."""
    hay = _haystack(type(item), item.id)
    for word in q.split():
        options = [_fold(word)]
        if "\u0900" <= word[0] <= "\u097f":     # joined Sanskrit hides an initial vowel: अवलम्ब् inside धैर्यमवलम्ब्
            options.append(_fold(iast(to_slp1(word, "devanagari"))))
        if not any(option in hay for option in options):
            return False
    return True


def _pick(items: Iterable[T], q: str | None, tag: str | None) -> list[T]:
    return [i for i in items if (tag is None or tag in i.tags) and (not q or not q.strip() or _matches(i, q))]


# ------------------------------------------------------------------ what other modules call

def idioms(q: str | None = None, tag: str | None = None) -> list[Idiom]:
    """Set phrases. `q` is searched in Sanskrit (Devanagari or Latin letters), Hindi and English."""
    return _pick(_items(Idiom, "idioms.yaml"), q, tag)


def maxims(q: str | None = None, tag: str | None = None) -> list[Maxim]:
    return _pick(_items(Maxim, "maxims.yaml"), q, tag)


def sayings(q: str | None = None, tag: str | None = None) -> list[Saying]:
    """Lines worth quoting, then the often misquoted ones; those carry a `correction` and the tag "misquoted"."""
    return _pick(_sayings(), q, tag)


def passages(tag: str | None = None, level: int | None = None) -> list[Passage]:
    """Glossed passages, easiest first."""
    return [p for p in _pick(_passages(), None, tag) if level is None or p.level == level]


def passage(id: str) -> Passage | None:
    return next((p for p in _passages() if p.id == id), None)


def patterns(level: int | None = None) -> list[Pattern]:
    """Frames to copy, easiest first."""
    return sorted((p for p in _items(Pattern, "patterns.yaml") if level is None or p.level == level), key=lambda p: p.level)


def faults() -> list[Fault]:
    return list(_items(Fault, "faults.yaml"))


def figures() -> list[Figure]:
    return list(_items(Figure, "figures.yaml"))


def checklist(kind: PieceKind | None = None) -> list[EditingStep]:
    """The steps for revising a finished piece, in order: those for every piece, and those for this kind."""
    steps = _items(EditingStep, "checklist.yaml")
    return sorted((s for s in steps if not s.kinds or kind in s.kinds), key=lambda s: s.order)


@lru_cache(maxsize=None)
def tags() -> dict[str, Bi]:
    """Every tag with its name in both languages."""
    return {key: Bi(**value) for key, value in _read("tags.yaml").items()}


_BY_MODEL: dict[type[Model], Any] = {
    Idiom: lambda: _items(Idiom, "idioms.yaml"),
    Maxim: lambda: _items(Maxim, "maxims.yaml"),
    Saying: _sayings,
}

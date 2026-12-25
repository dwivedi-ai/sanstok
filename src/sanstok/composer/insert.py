"""Putting a word the person chose, in the form they chose, where their cursor is."""

from __future__ import annotations

from .. import reader
from ..contracts import Bi, Edit, Features, Form, Reading, Style, Suggestion, Word
from . import words
from .draft import Item, flags_for, style_of
from .edits import Written, put_in
from .errors import CannotBuild
from .wording import TENSES, WHO, bi, form_name, krt


def insert_form(text: str, cursor: int, entry_id: str, features: Features, style: Style = "lasting") -> Suggestion:
    """Put one form of a dictionary word at the cursor: right spacing, in the script and the joining style of the text.
    `style` is the person's usual one, for a text that does not show it.

    Inside a word the cursor counts as standing after it. Raises `CannotBuild` if the word has no such form, or if the
    text around the cursor is joined in a way that a new word would break.
    """
    if not 0 <= cursor <= len(text):
        raise CannotBuild("यह जगह पाठ के बाहर है।", "This place is outside the text.")
    entry = words.entry(entry_id)
    form = _form(entry_id, features)
    new = Item(form.text.slp1, flags_for(form.text.slp1, form.features, entry.lemma.slp1))
    written = _write(text, cursor, new, style)
    if written is None:
        raise CannotBuild("यहाँ शब्द आपस में ऐसे जुड़े हैं कि बीच में नया शब्द ठीक से नहीं बैठता। पहले उन्हें अलग लिखिए।",
                          "The words here are joined so that a new one does not fit between them. Write them apart first.")
    return Suggestion(text=form.text, entry_id=entry_id, features=form.features, why=_why(entry_id, form), edits=written.edits, result=written.result)


def _form(entry_id: str, f: Features) -> Form:
    entry = words.entry(entry_id)
    if entry.verb is None:
        if entry.nominal is None:
            return words.unchanging(entry)
        if f.case is None or f.number is None:
            raise CannotBuild("विभक्ति और वचन दोनों बताइए।", "Say both the case and the number.")
        return words.noun(words.spec_of(entry), f.gender or words.gender_of(entry), f.case, f.number)
    spec = entry.verb.model_copy(update={"derived": f.derived}) if f.derived else entry.verb
    if f.krt in ("tva", "ya_absolutive", "tum"):
        return words.fixed(spec, f.krt)
    if f.krt:
        if f.case is None or f.number is None or f.gender is None:
            raise CannotBuild("लिंग, विभक्ति और वचन तीनों बताइए।", "Say the gender, the case and the number.")
        return words.participle(spec, f.krt, f.gender, f.case, f.number)
    if f.lakara is None or f.person is None or f.number is None:
        raise CannotBuild("काल, पुरुष और वचन तीनों बताइए।", "Say the tense, the person and the number.")
    return words.finite(spec, f.lakara, f.person, f.number, f.voice or "active", f.pada)


def _why(entry_id: str, form: Form) -> Bi:
    name, f = words.gloss(entry_id), form.features
    if f.lakara:
        what = bi(f"{TENSES[f.lakara].hi}, {WHO[f.person, f.number].hi}", f"{TENSES[f.lakara].en}, {WHO[f.person, f.number].en}")
    elif f.case:
        what = form_name(f)
        what = bi(f"{krt(f.krt).hi}; {what.hi}", f"{krt(f.krt).en}; {what.en}") if f.krt in words.NOMINAL_KRT else what
    elif f.krt:
        what = krt(f.krt)
    else:
        what = bi("यह शब्द कभी नहीं बदलता", "this word never changes")
    return bi(f"“{name.hi}”: {what.hi}।", f"“{name.en}”: {what.en}.")


# ------------------------------------------------------------------ the place

def _write(text: str, cursor: int, new: Item, usual: Style) -> Written | None:
    """Edits and the whole text after them."""
    if not text.strip():
        return put_in(text, (0, len(text)), [], 0, new, usual, "devanagari")
    reading = reader.read(text)
    group = _around(reading, cursor)
    if not group:
        return _alone(text, cursor, new, reading)
    line = [Item(w.text.slp1, _flags(w), (0, n)) for n, w in enumerate(group)]
    span = group[0].start, group[-1].end
    at = sum(1 for w in group if w.start < cursor)
    style = style_of(text[span[0] : span[1]], line, usual)
    written = put_in(text, span, line, at, new, style, reading.script)
    return written and Written(written.edits, text[: span[0]] + written.result + text[span[1] :])


def _around(reading: Reading, cursor: int) -> list[Word]:
    """The words of the sentence at the cursor between two punctuation marks, all that a new word can touch."""
    marks = [t for t in reading.tokens if t.kind not in ("word", "space")]
    left = max((t.end for t in marks if t.end <= cursor), default=0)
    right = min((t.start for t in marks if t.start >= cursor), default=len(reading.text))
    return [w for s in reading.sentences for w in s.words if left <= w.start and w.end <= right]


def _alone(text: str, cursor: int, new: Item, reading: Reading) -> Written:
    """Between two marks there is no neighbour to join."""
    put = put_in("", (0, 0), [], 0, new, "lasting", reading.script).result
    lead = "" if cursor == 0 or text[cursor - 1].isspace() else " "
    trail = "" if cursor == len(text) or text[cursor].isspace() or text[cursor] in "।॥.,?!" else " "
    piece = f"{lead}{put}{trail}"
    return Written([Edit(start=cursor, end=cursor, text=piece)], text[:cursor] + piece + text[cursor:])


def _flags(word: Word) -> frozenset[str]:
    if not word.analyses:
        return frozenset()
    chosen = word.analyses[word.chosen]
    return flags_for(word.text.slp1, chosen.features, chosen.lemma.slp1)

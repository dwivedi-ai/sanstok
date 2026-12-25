"""The one-click view: everything a word can become, in one object.

A learner sees present, past, future and command first; `level` says when the rest is worth showing. Every button carries
a sample form, and names the table it opens where there is one. A verb has some fifty tables, so a screen should ask for
`family(entry, upto=3, tables=False)` first, for the rest when the reader wants more, and for one `table` at a time. Ids:

    lat.P.active  lat.A.passive          a tense, by set of endings and voice
    impersonal                           one form per tense
    ta.m  ta.f  ta.n                     declension of a participle or noun made from the verb
    causative.lat.P.active               the same, of the verb "make do"
    m  f  n  mfn                         declension of a noun, adjective, pronoun or numeral
"""

from __future__ import annotations

import gc
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from functools import lru_cache

from ..contracts import Bi, Cell, Derivation, DerivationStep, Entry, Family, Features, Form, Krt, NominalSpec, RuleRef, Table, Transformation, VerbSpec, sa
from . import derivation, finite, krdanta, wording
from .engine import Verb
from .nominal import decline, decline_cell, nominal_transformations
from .wording import Wording

TENSES = ("lat", "lan", "lrt", "lot", "vidhilin", "lit", "lut", "lun", "lrn", "ashirlin")
PARTICIPLES = ("ta", "tavat", "at", "ana", "ya_passive", "tavya", "aniya", "ya_gerundive", "syat", "syamana")
UNCHANGING = ("tva", "ya_absolutive", "tum")
NOUNS = ("ana_noun", "ti_noun", "a_noun", "tr", "aka", "in_agent")

# What a derived verb shows inside the family of the plain verb. Its own entry shows all of it.
DERIVED_TENSES = {"causative": ("lat", "lan", "lrt", "lot", "vidhilin"), "desiderative": ("lat", "lan"), "intensive": ("lat",)}
DERIVED_WORDS = {"causative": ("ta", "tva", "ya_absolutive", "tum"), "desiderative": (), "intensive": ()}


@contextmanager
def _collector_paused() -> Iterator[None]:
    """A family is some thirty thousand new objects, all of them kept: looking for garbage meanwhile doubles the time."""
    was_on = gc.isenabled()
    gc.disable()
    try:
        yield
    finally:
        if was_on:
            gc.enable()


def family(entry: Entry, upto: int = 5, tables: bool = True) -> Family:
    """Everything this word can become, as far as learner level `upto`. Without `tables` only the buttons are made, which
    is several times faster. Treat the result as read-only: it is kept and handed out again."""
    if entry.verb is not None:
        spec = entry.verb
        has_object = any(f.role == "object" for s in entry.senses for f in s.frames)
        with _collector_paused():
            buttons, opened = _verb(finite.verb_of(spec), tuple(spec.padas), has_object, upto, tables)
    elif entry.nominal is not None:
        buttons = [b for b in nominal_transformations(entry) if b.level <= upto]
        opened = decline(entry.nominal) if tables else []
    else:
        buttons, opened = [_fixed(entry)], []
    return Family(entry_id=entry.id, lemma=entry.lemma, transformations=buttons, tables=opened)


def explain(entry: Entry, features: Features, text: str = "") -> Derivation:
    """Explain the usual form that `features` describe, or another permitted one named by `text` (SLP1).

    Raises ValueError when the word has no such form."""
    try:
        return derivation.explain(entry, features, text)
    except ValueError:
        # Words made from this word (devatva, tftIya, mA gamaH) have a rule and a reason, but no record of single steps.
        whole = family(entry)
        for button in whole.transformations:
            if button.sample.text.slp1 == text and button.sample.features == features:
                return _in_one_step(entry, button, button.sample)
        for button in whole.transformations:
            table = next((t for t in whole.tables if t.id == button.table), None)
            for form in (f for row in (table.cells if table else ()) for cell in row if cell.features == features for f in cell.forms):
                if form.text.slp1 == text:
                    return _in_one_step(entry, button, form)
        raise


def _in_one_step(entry: Entry, button: Transformation, form: Form) -> Derivation:
    meaning = derivation.first_meaning(entry) or button.title
    step = DerivationStep(rule=form.rules[0] if form.rules else None, before=entry.lemma, after=form.text, say=form.note or button.title)
    return Derivation(form=form, parts=[(entry.lemma, meaning)], simple=button.explain, steps=[step])


def table(entry: Entry, table_id: str) -> Table | None:
    """The one table that a button names, made on its own."""
    if entry.verb is None:
        return next((t for t in decline(entry.nominal) if t.id == table_id), None) if entry.nominal else None
    found = _table(finite.verb_of(entry.verb), tuple(entry.verb.padas), table_id)
    return found or next((t for t in family(entry).tables if t.id == table_id), None)


def _table(verb: Verb, padas: tuple[str, ...], table_id: str) -> Table | None:
    head, _, rest = table_id.partition(".")
    if head in DERIVED_TENSES and not verb.derived:
        inner = _table(replace(verb, derived=head), (), rest)
        return inner and inner.model_copy(update={"id": table_id})
    if head in TENSES:
        made = finite.conjugate(_spec(verb, padas), head, rest.rpartition(".")[2])
    elif head in wording.KRT:
        made = declension(verb, head)
    else:
        made = []
    return next((t for t in made if t.id == table_id), None)


def _fixed(entry: Entry) -> Transformation:
    """Indeclinables and prefixes have nothing to change. Of a verb or noun that the dictionary could not place we must
    not say that: we just cannot make its forms."""
    key = {"ind": "unchanging", "prefix": "prefix"}.get(entry.pos, "unknown")
    return _button(key, "indeclinable", wording.for_fixed(entry.pos), Form(text=entry.lemma, features=Features(pos=entry.pos)))


def _button(key: str, group: str, words: Wording, sample: Form, table: str | None = None, *, title: Bi | None = None,
            level: int | None = None) -> Transformation:
    return Transformation(id=key, group=group, title=title or words.title, explain=words.explain, sample=sample,
                          level=min(level or words.level, 5), table=table)


def _with(title: Bi, extra: Bi) -> Bi:
    return Bi(hi=f"{title.hi} ({extra.hi})", en=f"{title.en} ({extra.en})")


Piece = tuple[Transformation, list[Table]]


@lru_cache(maxsize=16)
def _verb(verb: Verb, padas: tuple[str, ...], has_object: bool, upto: int,
          full: bool) -> tuple[list[Transformation], list[Table]]:
    pieces = [*_tenses(verb, padas, upto), *_prohibition(verb, padas), *_voices(verb, padas, has_object, upto),
              *_words(verb, UNCHANGING, upto, full),
              *_words(verb, PARTICIPLES, upto, full, passive=has_object or verb.root.takes_object or bool(verb.prefixes)),
              *_words(verb, NOUNS, upto, full)]
    if not verb.derived:
        for kind in ("causative", "desiderative", "intensive"):
            pieces += _derived(verb, kind, upto, full)
    elif verb.derived == "desiderative":
        pieces += _wanting(verb)
    pieces = sorted((piece for piece in pieces if piece[0].level <= upto), key=lambda piece: piece[0].level)
    tables = {table.id: table for _, more in pieces for table in more}
    return [button for button, _ in pieces], list(tables.values()) if full else []


# ------------------------------------------------------------------ finite

def _spec(verb: Verb, padas: tuple[str, ...] = ()) -> VerbSpec:
    return VerbSpec(root=verb.root.name, gana=verb.root.gana, prefixes=list(verb.prefixes), upadesha=verb.root.upadesha,
                    padas=list(padas), derived=verb.derived)


def _sample(table: Table) -> Form:
    return next(cell.forms[0] for row in table.cells for cell in row if cell.forms)


def _tenses(verb: Verb, padas: tuple[str, ...], upto: int) -> Iterator[Piece]:
    for lakara in TENSES:
        words = wording.TENSES[lakara]
        if words.level > upto:
            continue
        for n, table in enumerate(finite.conjugate(_spec(verb, padas), lakara)):
            if n == 0:
                yield _button(lakara, "tense", words, _sample(table), table.id), [table]
            else:
                pada = table.id.split(".")[1]
                yield _button(f"{lakara}.{pada}", "tense", words, _sample(table), table.id, level=words.level + 2,
                              title=_with(words.title, wording.SECOND_SET[pada])), [table]


def _prohibition(verb: Verb, padas: tuple[str, ...]) -> Iterator[Piece]:
    found = finite.without_augment(_spec(verb, padas))
    if found:
        yield _button("prohibition", "tense", wording.PROHIBITION,
                      found[0].model_copy(update={"text": sa("mA " + found[0].text.slp1)})), []


def _voices(verb: Verb, padas: tuple[str, ...], has_object: bool, upto: int) -> Iterator[Piece]:
    """A verb with an object has a passive; one without has an impersonal. A prefix can turn the one into the other
    (BavATi 'is', anuBavati 'experiences'), so a prefixed verb of the second kind gets both."""
    transitive = has_object or verb.root.takes_object
    if transitive or verb.prefixes:
        for lakara in TENSES:
            if wording.PASSIVE_LEVEL.get(lakara, 5) > upto:
                continue
            for table in finite.conjugate(_spec(verb, padas), lakara, "passive"):
                yield _button(f"passive.{lakara}", "voice", wording.passive(lakara), _sample(table), table.id), [table]
    if not transitive and upto >= 3:
        table = _impersonal(verb)
        words = Wording(wording.IMPERSONAL_TITLE, wording.IMPERSONAL, 3)
        yield _button("impersonal", "voice", words, _sample(table), table.id), [table]


def _impersonal(verb: Verb) -> Table:
    tables = [finite.conjugate(_spec(verb), lakara, "impersonal")[0] for lakara in TENSES]
    return Table(id="impersonal", title=wording.IMPERSONAL_TITLE, explain=wording.IMPERSONAL,
                 rows=[t.title for t in tables], columns=[wording.IMPERSONAL_TITLE], cells=[t.cells[0] for t in tables])


# ------------------------------------------------------------------ participles, nouns, words that do not change

def _words(verb: Verb, kinds: tuple[Krt, ...], upto: int, full: bool, passive: bool = True) -> Iterator[Piece]:
    for krt in kinds:
        if wording.KRT[krt].level > upto or krt == "ya_passive" and not passive:
            continue
        forms = krdanta.nonfinite(_spec(verb), krt)
        if not forms or (krt in ("ti_noun", "a_noun") and forms[0].status == "rare"):
            continue
        words = wording.KRT[krt]
        if krt in UNCHANGING:
            yield _button(krt, "indeclinable", words, forms[0]), []
            continue
        gender = "n" if krt in ("tavya", "aniya", "ya_gerundive") else krdanta.nominal_spec(verb, krt, "").genders[0]
        if not full:
            yield _button(krt, "participle" if krt in PARTICIPLES else "noun", words, _first(verb, krt, gender), f"{krt}.{gender}"), []
            continue
        # For the rarer words one gender is enough here; `participle` and `decline` give the others.
        tables = list(declension(verb, krt, None if words.level < 4 else gender))
        table = next(t for t in tables if t.id == f"{krt}.{gender}")
        yield _button(krt, "participle" if krt in PARTICIPLES else "noun", words, _sample(table), table.id), tables


def _first(verb: Verb, krt: Krt, gender: str) -> Form:
    """The form in the first box of the declension, without making the rest."""
    base = krdanta.nonfinite(_spec(verb), krt)[0]
    form = decline_cell(krdanta.nominal_spec(verb, krt, base.text.slp1), gender, 1, 1)[0]
    own = {"krt": krt, "derived": base.features.derived, "voice": base.features.voice}
    return form.model_copy(update={"features": form.features.model_copy(update=own)})


@lru_cache(maxsize=32)
def declension(verb: Verb, krt: Krt, gender: str | None = None) -> tuple[Table, ...]:
    """The declension of a participle or noun, in one gender or all; each form says which verb form it is."""
    base = krdanta.nonfinite(_spec(verb), krt)[0]
    spec = krdanta.nominal_spec(verb, krt, base.text.slp1)
    if gender:
        spec = spec.model_copy(update={"genders": [gender]})
    own = {"krt": krt, "derived": base.features.derived, "voice": base.features.voice}
    return tuple(_relabel(table, f"{krt}.{table.id}", own) for table in decline(spec))


def _relabel(table: Table, key: str, own: dict) -> Table:
    """A copy whose cells say which verb form they belong to. `model_construct` skips the checks: the values come from
    checked objects, and there are thousands of them."""
    rows = []
    for row in table.cells:
        cells = []
        for cell in row:
            features = Features.model_construct(**{**cell.features.__dict__, **own})
            forms = [Form.model_construct(**{**form.__dict__, "features": features}) for form in cell.forms]
            cells.append(Cell.model_construct(features=features, label=cell.label, forms=forms))
        rows.append(cells)
    return Table.model_construct(**{**table.__dict__, "id": key, "cells": rows})


# ------------------------------------------------------------------ make do, want to do, do again and again

def _derived(verb: Verb, kind: str, upto: int, full: bool) -> Iterator[Piece]:
    new, words = replace(verb, derived=kind), wording.DERIVED[kind]
    if words.level > upto:
        return
    for lakara in DERIVED_TENSES[kind]:
        found = finite.conjugate(_spec(new), lakara)
        if not found:
            return
        table = found[0].model_copy(update={"id": f"{kind}.{found[0].id}"})
        tense = wording.TENSES[lakara]
        key, title = (kind, words.title) if lakara == "lat" else (f"{kind}.{lakara}", _with(words.title, tense.title))
        extra = 0 if lakara == "lat" else 1
        yield _button(key, "derived", words, _sample(table), table.id, title=title, level=words.level + extra), [table]
    for krt in DERIVED_WORDS[kind]:
        forms = krdanta.nonfinite(_spec(new), krt)
        if forms:
            sample, tables, opens = forms[0], [], None
            if krt not in UNCHANGING and not full:
                gender = krdanta.nominal_spec(new, krt, "").genders[0]
                sample, opens = _first(new, krt, gender), f"{kind}.{krt}.{gender}"
            elif krt not in UNCHANGING:
                tables = [t.model_copy(update={"id": f"{kind}.{t.id}"}) for t in declension(new, krt)]
                sample, opens = _sample(tables[0]), tables[0].id
            yield _button(f"{kind}.{krt}", "derived", words, sample, opens, level=words.level + 1,
                          title=_with(words.title, wording.KRT[krt].title)), tables
    if kind == "desiderative":
        yield from _wanting(new)


def _wanting(verb: Verb) -> Iterator[Piece]:
    """cikIrzA, the wish to do (3.3.102); cikIrzu, who wishes to do (3.2.168)."""
    stem = finite.conjugate(_spec(verb), "lat")[0].cells[0][0].forms[0].text.slp1[:-3]
    for key, title, spec, rule in (("wish", wording.WISH, NominalSpec(stem=stem + "A", genders=["f"]), "3.3.102"),
                                   ("wishing", wording.WISHING, NominalSpec(stem=stem + "u", pos="adj", genders=["m"]), "3.2.168")):
        gender = spec.genders[0]
        sample = decline_cell(spec, gender, 1, 1)[0]
        features = sample.features.model_copy(update={"derived": "desiderative"})
        tables = [_relabel(t, f"{key}.{t.id}", {"derived": "desiderative"}) for t in decline(spec)]
        yield _button(key, "derived", wording.WANTING, sample.model_copy(update={"features": features, "rules": [RuleRef(id=rule)]}),
                      f"{key}.{gender}", title=title), tables

"""Paradigms as the tables, cells and forms of the contracts."""

from __future__ import annotations

from functools import lru_cache

from ...contracts import Bi, Cell, Features, Form, NominalSpec, RuleRef, Table, sa
from . import texts
from .classes import guess, has_table, tidy
from .derive import Derived, degree_stems, feminine_stems
from .paradigm import Made, Word, class_of, paradigm, respelled

DEFAULT_RULE = "4.1.2"                      # the list of case endings itself


def decline(spec: NominalSpec) -> list[Table]:
    """One table per gender (one for all genders in the case of asmad, paYcan, kati). Empty for grammarians'
    labels such as liN. Do not modify the tables: they are kept and handed out again."""
    word = Word.of(spec)
    if not has_table(word.stem):
        return []
    return [_table(word, gender) for gender in (["mfn"] if word.genderless else word.genders)]


def decline_cell(spec: NominalSpec, gender: str | None, case: int, number: int) -> list[Form]:
    """Every permitted form of one box, usual first; empty if the form does not exist."""
    word = Word.of(spec)
    return list(_cells(word, "mfn" if word.genderless else gender or word.genders[0])[case - 1][number - 1].forms)


def stem_class(spec: NominalSpec) -> str:
    """The class of the stem in the first gender of the word: a key of `stem_classes()`."""
    word = Word.of(spec)
    return "special" if word.genderless else class_of(word, word.genders[0])


def stem_classes() -> dict[str, Bi]:
    return dict(texts.CLASSES)


def feminine(spec: NominalSpec) -> list[NominalSpec]:
    """The feminine word or words, usual first. Empty for a noun whose feminine only a dictionary can tell."""
    if spec.pos in ("n", "name") and spec.genders == ["f"]:
        return []
    spec = respelled(spec)
    found = [d.stem for d in feminine_stems(spec.stem, spec.pos, spec.klass, spec.feminine)]
    klass = {s: _feminine_klass(spec, s) for s in found}
    return [NominalSpec(stem=s, pos=spec.pos, genders=["f"], feminine=s, klass=klass[s]) for s in found]


def comparative(spec: NominalSpec) -> list[NominalSpec]:
    """"more ...", usual first; empty for words that cannot be compared."""
    return [_compared(d) for d in degree_stems(respelled(spec).stem, spec.pos, spec.klass, False)]


def superlative(spec: NominalSpec) -> list[NominalSpec]:
    """"most ...", usual first; empty for words that cannot be compared."""
    return [_compared(d) for d in degree_stems(respelled(spec).stem, spec.pos, spec.klass, True)]


def _compared(derived: Derived) -> NominalSpec:
    return NominalSpec(stem=derived.stem, pos="adj", genders=["m", "f", "n"])


def _feminine_klass(spec: NominalSpec, stem: str) -> str:
    """sarvA keeps the pronoun pattern: sarvasyE."""
    own = class_of(Word.of(spec), "m")
    return own if own.startswith("pron_") and stem[-1] == "A" else guess(tidy(stem), "n", "f")


# ------------------------------------------------------------------ building

@lru_cache(maxsize=256)
def _cells(word: Word, gender: str) -> list[list[Cell]]:
    made = paradigm(word, gender)
    shown = None if gender == "mfn" else gender
    rows = []
    for case in range(1, 9):
        row = []
        for number in (1, 2, 3):
            features = Features(pos=word.pos, gender=shown, case=case, number=number)
            forms = [form(m, features) for m in made.get((case, number), ())]
            row.append(Cell(features=features, label=texts.CELLS[case, number], forms=forms))
        rows.append(row)
    return rows


def form(made: Made, features: Features) -> Form:
    return Form(text=sa(made.text), features=features, status=made.status,
                rules=[RuleRef(id=r) for r in made.recipe.rules or (DEFAULT_RULE,)],
                note=texts.NOTES[made.recipe.note] if made.recipe.note else None)


@lru_cache(maxsize=256)
def _table(word: Word, gender: str) -> Table:
    name = texts.GENDERS[gender]
    stem = sa(word.stem.replace("-", ""))
    return Table(id=gender, title=Bi(hi=f"{stem.deva}: {name.hi}", en=f"{stem.iast}: {name.en}"),
                 explain=_explain(word, gender), rows=list(texts.ROWS), columns=list(texts.COLUMNS), cells=_cells(word, gender))


def _explain(word: Word, gender: str) -> Bi:
    klass = "special" if gender == "mfn" else class_of(word, gender)
    lines = [texts.CLASSES[klass], texts.HOW_TO_READ]
    if gender != "mfn" and (word.pos == "adj" or word.pos == "num"):
        lines.append(texts.AGREES)
    return Bi(hi=" ".join(t.hi for t in lines), en=" ".join(t.en for t in lines))

"""From a word to all its forms, still as plain data: cell -> forms, usual first."""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import lru_cache

from ...contracts import NominalSpec
from . import consonant_stems, numerals, pronouns, special_nouns, vowel_stems
from .classes import SPECIAL, guess, has_table, respell, split_compound, tidy
from .derive import feminine_of_noun, feminine_stems
from .notation import Cells, Recipe
from .sounds import Change, finish


# Where usage prefers another form than the tables put first: the usual form or forms of a box.
# Counts: note 03, section 9 (corpus of classical texts, DCS).
_USUAL: dict[tuple[str, str], dict[tuple[int, int], tuple[str, ...]]] = {
    ("pUrva", "mn"): {(5, 1): ("pUrvAt",), (7, 1): ("pUrve",)},
    ("para", "mn"): {(5, 1): ("parasmAt", "parAt"), (7, 1): ("pare",)},
    ("apara", "mn"): {(7, 1): ("apare",)},
    ("avara", "mn"): {(1, 3): ("avarAH",), (7, 1): ("avare",)},
    ("dakziRa", "mn"): {(1, 3): ("dakziRAH",), (5, 1): ("dakziRAt",), (7, 1): ("dakziRe",)},
    ("uttara", "mn"): {(1, 3): ("uttarAH",), (5, 1): ("uttarAt",), (7, 1): ("uttare",)},
    ("sva", "mn"): {(1, 3): ("sve", "svAH"), (5, 1): ("svAt",), (7, 1): ("sve",)},
    ("antara", "mn"): {(1, 3): ("antarAH",), (5, 1): ("antarAt",), (7, 1): ("antare",)},
    ("nema", "m"): {(1, 3): ("neme", "nemAH")},
    ("rAjan", "m"): {(7, 1): ("rAjani", "rAjYi")},
    ("mUrDan", "m"): {(7, 1): ("mUrDni", "mUrDani")},
    ("ahan", "n"): {(1, 2): ("ahanI",), (2, 2): ("ahanI",), (8, 2): ("ahanI",), (7, 1): ("ahani",)},
    ("nAman", "n"): {(1, 2): ("nAmanI",), (2, 2): ("nAmanI",), (8, 2): ("nAmanI",)},
    ("SrI", "f"): {(4, 1): ("Sriye", "SriyE"), (7, 1): ("SriyAm",)},
    ("DI", "f"): {(7, 1): ("Diyi", "DiyAm")},
    ("hfdaya", "n"): {(3, 1): ("hfdayena", "hfdA"), (7, 1): ("hfdi", "hfdaye")},
    ("niSA", "f"): {(7, 1): ("niSi", "niSAyAm")},
    ("mAsa", "m"): {(7, 1): ("mAsi", "mAse")},
}


@dataclass(frozen=True, slots=True)
class Made:
    """One finished form and everything needed to explain it."""
    text: str
    recipe: Recipe
    status: str
    changes: tuple[Change, ...]
    base: str                                  # the stem it was made from (a feminine stem, perhaps)
    klass: str


Paradigm = dict[tuple[int, int], tuple[Made, ...]]


def respelled(spec: NominalSpec) -> NominalSpec:
    stem = respell(spec.stem)
    return spec if stem == spec.stem else spec.model_copy(update={"stem": stem})


@dataclass(frozen=True, slots=True)
class Word:
    """The parts of a NominalSpec that decide its forms, hashable."""
    stem: str
    pos: str
    genders: tuple[str, ...]
    feminine: str = ""
    only_number: int = 0
    klass: str = ""

    @classmethod
    def of(cls, spec: NominalSpec) -> Word:
        return cls(respell(spec.stem), spec.pos, tuple(spec.genders), spec.feminine, spec.only_number or 0, spec.klass)

    @property
    def genderless(self) -> bool:
        """asmad, paYcan, kati: one set of forms for all genders."""
        return (self.pos == "pron" and self.stem in (*pronouns.PERSONAL, *pronouns.COUNTING)
                or self.pos == "num" and (numerals.is_genderless(self.stem) or self.stem in pronouns.COUNTING))

    @property
    def adjectival(self) -> bool:
        """May the neuter also be declined like the masculine (7.1.74)? Only a word that has a masculine: sAnu, not svasti."""
        return self.pos not in ("n", "name") or len(self.genders) > 1 and "m" in self.genders


def class_of(word: Word, gender: str) -> str:
    return word.klass or guess(tidy(word.stem), word.pos, gender)


def _table(stem: str, klass: str, gender: str, pos: str, adjectival: bool) -> Cells | None:
    """The table for one stem in one gender. The hyphen of a compound is still in the stem."""
    head, last = split_compound(tidy(stem))
    whole = head + last
    if klass == SPECIAL:
        if pos in ("num", "adj", "pron") and not head and numerals.is_special(whole) and not pronouns.is_special(whole):
            return numerals.cells(whole, gender)
        if pos in ("num", "adj", "pron") and not head and pronouns.is_special(whole):
            return pronouns.cells(whole, gender)
        if pos == "num" and numerals.is_genderless(whole):
            return numerals.cells(whole, gender)
        table = special_nouns.cells(last, gender, adjectival)
        return table and {key: tuple(replace(r, stem=head + r.stem) for r in options) for key, options in table.items()}
    if klass in vowel_stems.CLASSES:
        out = vowel_stems.cells(klass, whole, gender, adjectival)
    else:
        out = consonant_stems.cells(klass, whole, gender)
    if out and pos == "num" and numerals.is_ten(whole):
        return numerals.as_units(out)
    return out


@lru_cache(maxsize=4096)
def paradigm(word: Word, gender: str) -> Paradigm:
    if word.genderless:
        return _finish_all([(word.stem, SPECIAL, "usual", "")], word, "m")
    if gender not in word.genders or not has_table(word.stem):
        return {}
    return _finish_all(_sources(word, gender), word, gender)


def _sources(word: Word, gender: str) -> list[tuple[str, str, str, str]]:
    """The stems whose tables make up this gender: (stem, class, status, note)."""
    own = (word.stem, class_of(word, gender), "usual", "")
    if gender != "f" or _has_own_feminine_table(word) or (not word.feminine and _keeps_stem_in_feminine(word)):
        return [own]
    found = [d.stem for d in feminine_stems(word.stem, word.pos, word.klass, word.feminine)]
    if not found and word.stem[-1] == "a":
        found = [feminine_of_noun(word.stem).stem]
    if not found:
        return [own]
    out = []
    for i, stem in enumerate(found):
        if stem == word.stem.replace("-", ""):
            out.append((word.stem, own[1], "usual", ""))
        else:
            klass = _feminine_class(stem, word, own[1])
            out.append((stem, klass, "usual" if i == 0 else "permitted", "" if i == 0 else "other_feminine"))
    return out


def _has_own_feminine_table(word: Word) -> bool:
    """tad, kim, idam and tri, catur, eka have a feminine table of their own (tAsAm, tisraH, ekasyE), whatever
    feminine stem a dictionary names (tA, tisf, ekA)."""
    own = pronouns.is_special(word.stem) or word.pos == "num" and numerals.is_special(word.stem)
    return word.pos in ("pron", "num", "adj") and own and word.stem != "uBaya"


def _keeps_stem_in_feminine(word: Word) -> bool:
    if word.pos not in ("adj", "pron") and word.genders == ("f",) and word.stem[-1] != "a":
        return True
    klass = class_of(word, "f")
    return klass == SPECIAL and word.stem not in ("uBaya",) or word.stem[-1] == "A"


def _feminine_class(stem: str, word: Word, own: str) -> str:
    """A pronoun adjective keeps its pattern in the feminine: sarva -> sarvasyE."""
    if own.startswith("pron_") and stem[-1] == "A":
        return own
    return guess(tidy(stem), "n", "f")


def _finish_all(sources: list[tuple[str, str, str, str]], word: Word, gender: str) -> Paradigm:
    out: dict[tuple[int, int], list[Made]] = {(c, n): [] for c in range(1, 9) for n in (1, 2, 3)}
    for stem, klass, status, note in sources:
        table = _table(stem, klass, gender, word.pos, word.adjectival)
        if table is None:
            raise ValueError(f"{stem!r} has no forms of class {klass!r} in gender {gender!r}")
        members = split_compound(tidy(stem))
        for key, options in table.items():
            for i, recipe in enumerate(options):
                recipe = replace(recipe, note=recipe.note or note)
                own = recipe.status or ("usual" if i == 0 else "permitted")
                _add(out[key], recipe, _weaker(own, status), members, stem, klass)
    if word.only_number:
        _limit(out, word)
    _prefer(out, word.stem, gender)
    return {key: tuple(sorted(made, key=lambda m: _RANK[m.status])) for key, made in out.items()}


def _prefer(out: dict[tuple[int, int], list[Made]], stem: str, gender: str) -> None:
    for genders in ("mn", gender):
        for key, usual in _USUAL.get((stem, genders), {}).items() if gender in genders else ():
            for box in (key, (8, 3)) if key == (1, 3) else (key,):               # calling many = the nominative
                if not any(m.text in usual for m in out[box]):                       # the neuter: svAni
                    continue
                made = sorted(out[box], key=lambda m: usual.index(m.text) if m.text in usual else len(usual))
                out[box] = [replace(m, status="usual" if m.text in usual else _weaker(m.status, "permitted")) for m in made]


_RANK = {"usual": 0, "permitted": 1, "rare": 2, "vedic": 3}


def _weaker(a: str, b: str) -> str:
    return max(a, b, key=_RANK.__getitem__)


def _add(made: list[Made], recipe: Recipe, status: str, members: tuple[str, str], stem: str, klass: str) -> None:
    words, changes = finish(recipe.stem, recipe.ending, *members, own_n=klass in vowel_stems.CLASSES)
    for i, text in enumerate(words):
        if any(m.text == text for m in made):
            continue
        note = recipe if i == 0 else replace(recipe, note="compound_n", rules=(*recipe.rules, "8.4.11"))
        made.append(Made(text, note, _weaker(status, "permitted" if i else "usual"), tuple(changes), stem, klass))


def _limit(out: dict[tuple[int, int], list[Made]], word: Word) -> None:
    """A word normally used in one number: the other numbers are marked rare, not hidden."""
    for (_, number), made in out.items():
        if number != word.only_number:
            made[:] = [replace(m, status="rare", recipe=replace(m.recipe, note="one_number")) for m in made]

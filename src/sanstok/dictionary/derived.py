"""Words that no dictionary lists because every speaker can make them: sundaratA "beauty", viSAlatara "larger", vidyArTinI
"student (woman)". Without an entry of their own they open the word they are made from."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache, lru_cache
from typing import Literal

from ..contracts import Analysis, Features, Gender, NominalSpec, Pos, sa
from . import keys, store

SCORE = 0.3                                         # below every word that has an entry


@dataclass(frozen=True, slots=True)
class Suffix:
    added: str
    replaced: str                                   # what the base ends with instead
    bases: tuple[str, ...]
    pos: Pos | None                                 # None = that of the base
    genders: tuple[Gender, ...]
    degree: Literal["", "comparative", "superlative"] = ""
    typed_only: bool = False                        # too many plain words end so: devA is devAH before a voiced letter


_ANY, _ADJ = ("adj", "n"), ("adj",)
SUFFIXES = (
    Suffix("tA", "", _ANY, "n", ("f",)), Suffix("tva", "", _ANY, "n", ("n",)),                      # 5.1.119
    Suffix("tara", "", _ADJ, "adj", ("m", "f", "n"), "comparative"), Suffix("tama", "", _ADJ, "adj", ("m", "f", "n"), "superlative"),
    Suffix("ikA", "aka", _ANY, None, ("f",)),                                                       # 4.1.4, 7.3.44
    Suffix("trI", "tf", _ANY, None, ("f",)), Suffix("inI", "in", _ANY, None, ("f",)),               # 4.1.5
    Suffix("A", "a", _ADJ, None, ("f",)), Suffix("I", "a", _ANY, None, ("f",)),
    Suffix("A", "a", ("n",), None, ("f",), typed_only=True),
)
_ALIKE = str.maketrans("R", "n")                    # -inI, but kAriRI


@cache
def _endings() -> dict[str, list[tuple[Suffix, Features]]]:
    """What a word ends with -> the suffix and the place in the table, from tables of the form engine."""
    from ..forms import decline
    out: dict[str, list[tuple[Suffix, Features]]] = defaultdict(list)
    for s in SUFFIXES:
        spec = NominalSpec(stem=f"pat{s.added}", pos=s.pos or "adj", genders=list(s.genders))
        for form in (f for table in decline(spec) for row in table.cells for cell in row for f in cell.forms):
            place = form.features
            if place.case != 8 and form.status == "usual":
                made = Features(pos=s.pos or "n", gender=place.gender, case=place.case, number=place.number, degree=s.degree)
                out[form.text.slp1[3:].translate(_ALIKE)].append((s, made))
    return dict(out)


@cache
def _longest() -> int:
    return max(map(len, _endings()))


def _base(stem: str, bases: tuple[str, ...]) -> tuple[int, str, str, float] | None:
    """The commonest entry with exactly this stem that the texts use or our own list has."""
    for n, entry_id, pos, pop, count, body in store.connection().execute(
            "SELECT n, id, pos, pop, count, body FROM entry WHERE fold = ? ORDER BY pop DESC LIMIT 6", (keys.fold(stem),)):
        nominal = json.loads(body).get("nominal")
        if pos in bases and nominal and nominal["stem"].replace("-", "") == stem and (count or pop >= 0.6):
            return n, entry_id, pos, pop
    return None


def _listed(stem: str) -> bool:
    return bool(store.connection().execute("SELECT 1 FROM entry WHERE fold = ? AND lemma = ? AND pos NOT IN ('v', 'ind')", (keys.fold(stem), stem)).fetchone())


def made_from(word: str, typed: bool = False) -> list[tuple[int, float, Analysis]]:
    """Row and popularity of the base word, and the analysis: its lemma is the word as made, its entry_id the base word.

    `typed`: somebody looks the word up, so that it may also be a bare stem (viSAlatara) or a feminine in -A of any noun.
    """
    store.connection()
    return list(_made_from(store.stamp(), word, typed))


@lru_cache(maxsize=20_000)
def _made_from(stamp: tuple[str, int, int], word: str, typed: bool) -> tuple[tuple[int, float, Analysis], ...]:
    out: list[tuple[int, float, Analysis]] = []
    for s, front, place in _readings(word, typed):
        if s.typed_only and (not typed or out):
            continue
        stem = front + s.replaced
        if len(front) < 3 or (found := _base(stem, s.bases) or (_base(f"{front}n", s.bases) if not s.replaced and front[-1] in "ai" else None)) is None:
            continue
        lemma = front + s.added
        if _listed(lemma):                          # it has an entry; that is for the other ways of looking up
            continue
        n, entry_id, pos, pop = found
        features = place.model_copy(update={"pos": s.pos or pos})
        out.append((n, pop, Analysis(lemma=sa(lemma), entry_id=entry_id, features=features, score=SCORE, source="forms")))
    return tuple(out)


def _readings(word: str, typed: bool) -> Iterator[tuple[Suffix, str, Features]]:
    plain = word.translate(_ALIKE)
    for size in range(min(_longest(), len(word) - 3), 0, -1):
        for s, place in _endings().get(plain[-size:], ()):
            yield s, word[:-size], place
    if typed:
        for s in SUFFIXES:
            if s.added.endswith("a") and word.endswith(s.added):
                yield s, word[: -len(s.added)], Features(pos=s.pos or "n", degree=s.degree)

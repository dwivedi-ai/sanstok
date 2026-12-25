"""Agreement: what the verb and the adjectives take from their nouns. Pure rules on numbers and genders, without any words.

Notes 07 section 1. The checker may call these too.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal, NamedTuple

from ..contracts import Gender, Number, Person


class Agrees(NamedTuple):
    """What a noun, or a group of nouns, asks of the words that agree with it."""
    person: Person
    number: Number
    gender: Gender
    living: bool | None = None               # a person or an animal; None = we do not know
    disputed: bool = False                   # masculine and feminine things together: the grammars differ on the gender


def number_of(count: int) -> Number:
    return 1 if count <= 1 else 2 if count == 2 else 3


def together(nouns: Sequence[Agrees], word: Literal["ca", "vA"] = "ca") -> Agrees:
    """Nouns joined by "and" are counted together; with "or" the nearest one, the last, decides."""
    if len(nouns) == 1:
        return nouns[0]
    if word == "vA":
        return nouns[-1]
    gender, disputed = mixed_gender(nouns)
    living = None if any(n.living is None for n in nouns) else all(n.living for n in nouns)
    person = min(n.person for n in nouns)                    # I before you before he (1.4.105-108)
    return Agrees(person, number_of(sum(n.number for n in nouns)), gender, living, disputed)


def mixed_gender(nouns: Sequence[Agrees]) -> tuple[Gender, bool]:
    """One gender stays; a neuter makes the group neuter (1.2.69); men and women together are masculine (1.2.67).

    For a masculine and a feminine thing Apte and Kale have the masculine, Speijer the neuter. We follow the two and say so.
    """
    genders = {n.gender for n in nouns}
    if len(genders) == 1:
        return genders.pop(), False
    if "n" in genders:
        return "n", False
    return "m", not all(n.living for n in nouns)

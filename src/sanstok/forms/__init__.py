"""Every form of every word, and why it looks that way.

    finite        tenses, persons and voices of a verb
    krdanta       words made straight from the root: participles, "having done", "to do", nouns
    nominal       nouns, adjectives, pronouns, numerals; also declines the participles
    one_click     everything one word can become, in one object
    derivation    how a form came about, step by step

Only `engine` talks to Vidyut. Where Vidyut is wrong or does not know the usual form, see `corrections` and `voice`.
"""

from __future__ import annotations

from ..contracts import VerbSpec
from .finite import conjugate, conjugate_cell, without_augment
from .krdanta import nonfinite, participle, participles
from .nominal import comparative, decline, decline_cell, feminine, stem_class, superlative
from .one_click import explain, family, table
from .roots import UnknownRoot, listings
from .voice import own_padas

__all__ = ["UnknownRoot", "analyse_verb_root", "comparative", "conjugate", "conjugate_cell", "decline", "decline_cell",
           "explain", "family", "feminine", "nonfinite", "participle", "participles", "stem_class", "superlative",
           "table", "without_augment"]


def analyse_verb_root(name: str) -> list[VerbSpec]:
    """Every root spelled so (SLP1), the one a writer most likely means first. `upadesha` tells the twins apart."""
    return [VerbSpec(root=r.name, gana=r.gana, upadesha=r.upadesha, padas=list(own_padas(r))) for r in listings(name)]

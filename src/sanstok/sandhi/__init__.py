"""Sandhi: how Sanskrit words change where they meet, forwards and backwards. Everything is in SLP1.

`join` and `splits` are exact inverses. See `linking` for the three writing styles and `shapes` for the flags.
"""

from .compounds import compound
from .inner import retroflex
from .joining import join
from .linking import Joint, Linked, link
from .numbers import Numeral, cardinal, number_value, ordinal
from .pausal import pausa
from .prefixes import is_prefix
from .shapes import Joined, Split
from .splitting import splits

__all__ = [
    "Joined", "Joint", "Linked", "Numeral", "Split", "cardinal", "compound", "is_prefix", "join", "link", "number_value", "ordinal",
    "pausa", "retroflex", "splits",
]

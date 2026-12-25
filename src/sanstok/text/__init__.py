"""Scripts and sounds: every way of writing Sanskrit in and out of SLP1, repairs, readings, syllables.

SLP1 is the code used inside sanstok: one ASCII character per sound (see `sounds`). `.` is a danda, `..` a double danda.
"""

from __future__ import annotations

from . import sounds
from .cleaning import align, clean, origins
from .latin import detect, readings
from .metre import syllables, weights
from .scripts import Aligned, deva, iast, render
from .sounds import normalize

__all__ = ["Aligned", "align", "clean", "deva", "detect", "iast", "normalize", "origins", "readings", "render",
           "sounds", "syllables", "to_slp1", "weights"]


def to_slp1(text: str, script: str | None = None) -> str:
    """Any supported writing -> SLP1, after repairing typing slips. The script is detected when not given.

    Text without diacritics gets its likeliest reading only; ask `readings` for the others, `align` for positions.
    """
    return align(text, script).slp1

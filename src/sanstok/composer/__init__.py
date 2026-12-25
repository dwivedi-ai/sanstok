"""The composer: from a meaning to a sentence, and from a sentence to what can be added or changed."""

from .advise import advise
from .build import build
from .changes import apply_change, changes
from .errors import CannotBuild
from .insert import insert_form

__all__ = ["CannotBuild", "advise", "apply_change", "build", "changes", "insert_form", "warm"]


def warm() -> None:
    """Open everything the first question would have to wait for."""
    text = "बालकः फलं खादति।"
    changes(text)
    advise(text, len(text))

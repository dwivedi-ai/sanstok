"""The library: rule cards, case frames, false friends; and idioms, maxims, sayings, passages."""

from .frames import FrameSet, accepted_cases, frame_ids, frame_sets, frames
from .friends import FalseFriend, false_friend, false_friends
from .rules import rule, rule_ids, rules

__all__ = [
    "FalseFriend", "FrameSet", "accepted_cases", "checklist", "false_friend", "false_friends", "faults", "figures",
    "frame_ids", "frame_sets", "frames", "idioms", "maxims", "passage", "passages", "patterns", "rule", "rule_ids",
    "rules", "sayings", "tags",
]

_TEXTS = {"checklist", "faults", "figures", "idioms", "maxims", "passage", "passages", "patterns", "sayings", "tags"}


def __getattr__(name: str):
    """The texts half is loaded on first use, so that the grammar half works without it."""
    if name in _TEXTS:
        from . import texts
        return getattr(texts, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

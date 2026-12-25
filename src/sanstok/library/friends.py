"""False friends: words a Hindi speaker knows that mean something else in Sanskrit."""

from __future__ import annotations

from functools import lru_cache

from pydantic import BaseModel, ConfigDict

from ..contracts import Bi, Sa, Source
from ._load import bi, read, sa_from_deva, slp1, source


class FalseFriend(BaseModel):
    model_config = ConfigDict(extra="forbid")
    word: Sa
    kind: str                       # "meaning" or "gender"
    hindi: Bi                       # what the word means (or its gender) in Hindi
    sanskrit: Bi                    # what it means (or its gender) in Sanskrit
    also: bool = False              # the Hindi sense exists in Sanskrit too
    warn: str                       # "always", "ask" (both senses exist) or "gender"
    say: Bi                         # the whole warning, ready to show
    instead: list[Sa] = []          # words to write for the Hindi sense
    sources: list[Source]


@lru_cache(maxsize=1)
def _friends() -> dict[str, list[FalseFriend]]:
    table: dict[str, list[FalseFriend]] = {}
    for item in read("false_friends.yaml"):
        friend = FalseFriend(
            word=sa_from_deva(item["word"]),
            kind=item["kind"],
            hindi=bi(item["hindi"]),
            sanskrit=bi(item["sanskrit"]),
            also=item.get("also", False),
            warn=item["warn"],
            say=bi(item["say"]),
            instead=[sa_from_deva(w) for w in item.get("instead", [])],
            sources=[source(s) for s in item["sources"]],
        )
        for key in {friend.word.slp1, *map(slp1, item.get("forms", []))}:
            table.setdefault(key, []).append(friend)
    return table


def false_friends(slp1: str | None = None) -> list[FalseFriend]:
    """Details for one word, or the whole list."""
    if slp1 is not None:
        return list(_friends().get(slp1, []))
    seen: dict[int, FalseFriend] = {id(f): f for group in _friends().values() for f in group}
    return list(seen.values())


def false_friend(slp1: str) -> Bi | None:
    """How the Hindi word misleads: in meaning, in gender, or both. None when it does not."""
    found = _friends().get(slp1)
    if not found:
        return None
    return Bi(hi=" ".join(f.say.hi for f in found), en=" ".join(f.say.en for f in found))

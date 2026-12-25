"""Saying no. A learner trusts every sentence we give, so when a correct one cannot be made we say why instead."""

from __future__ import annotations

from ..contracts import Bi


class CannotBuild(ValueError):
    """There is no sentence we can vouch for. `message` tells the writer why, and what to do instead."""

    def __init__(self, hi: str, en: str) -> None:
        super().__init__(en)
        self.message = Bi(hi=hi, en=en)

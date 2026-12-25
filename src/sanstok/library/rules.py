"""Rule cards: one plain explanation per grammar rule, found by sutra number or by name."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from ..contracts import RuleCard
from ._load import bi, example, read, sa_from_deva, source


def _card(item: dict[str, Any]) -> RuleCard:
    sutra = item.get("sutra")
    return RuleCard(
        id=item["id"],
        title=bi(item["title"]),
        say=bi(item["say"]),
        detail=bi(item.get("detail")),
        sutra=sa_from_deva(sutra) if sutra else None,
        examples=[example(e) for e in item.get("examples", [])],
        wrong=[example(e) for e in item.get("wrong", [])],
        sources=[source(s) for s in item["sources"]],
        level=item["level"],
        disputed=bi(item.get("disputed")),
        see=item.get("see", []),
    )


@lru_cache(maxsize=1)
def _library() -> tuple[dict[str, RuleCard], dict[str, str]]:
    cards: dict[str, RuleCard] = {}
    covered: dict[str, str] = {}
    for item in read("cards_*.yaml"):
        card = _card(item)
        if card.id in cards:
            raise ValueError(f"rule {card.id} is defined twice ({item['_file']})")
        cards[card.id] = card
        for other in item.get("covers", []):
            covered.setdefault(other, card.id)
    return cards, {k: v for k, v in covered.items() if k not in cards}


def rule(id: str) -> RuleCard | None:
    """The card for a rule. A small sutra explained on a neighbour's card returns that card."""
    cards, covered = _library()
    return cards.get(id) or cards.get(covered.get(id, ""))


def rules(level: int | None = None) -> list[RuleCard]:
    """All cards, or those a learner of this level newly needs."""
    return [c for c in _library()[0].values() if level is None or c.level == level]


def rule_ids(covered: bool = False) -> list[str]:
    """Ids that `rule` answers. With `covered`, also sutras explained on another card."""
    cards, others = _library()
    return [*cards, *others] if covered else list(cards)

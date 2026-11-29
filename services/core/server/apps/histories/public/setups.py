"""Set-ups of final-table hands that fit push/fold, as other modules see them."""

from typing import final

import msgspec


@final
class Setup(msgspec.Struct, frozen=True):
    """Blinds and stacks before posting, in preflop order, with Hero's seat."""

    hand: str
    tournament: str
    level: int
    small_blind: int
    big_blind: int
    ante: int
    stacks: tuple[int, ...]
    forced: bool
    hero: int
    hero_cards: tuple[str, ...]

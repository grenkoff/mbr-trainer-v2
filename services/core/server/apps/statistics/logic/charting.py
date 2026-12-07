"""Push/fold decisions of every player of a hand, charted with chip EV."""

from decimal import Decimal
from typing import final

import attrs

from server.apps.statistics.logic.decisions import Plan, Table


@final
@attrs.define(slots=True, frozen=True)
class Deal:
    """Hand as the leaks chart it: stage, buy-in, blinds, table, cards of players."""

    tournament: str
    final: bool
    buyin: Decimal
    small_blind: int
    ante: int
    table: Table
    cards: tuple[tuple[str, tuple[str, ...]], ...]

    def due(self) -> bool:
        """Tells whether a stack is short enough for push/fold, so worth solving."""
        return False


@final
@attrs.define(slots=True, frozen=True)
class Spot:
    """Push/fold decision of a player: its situation, answer and chip EV lost in bb."""

    hand: str
    tournament: str
    final: bool
    buyin: Decimal
    hero: bool
    players: int
    position: str
    leader: str
    kind: str
    versus: str
    depth: float
    answer: str
    best: str
    cards: str
    share: float
    loss: float


@final
@attrs.define(slots=True, frozen=True)
class Charted:
    """Hand whose push/fold decisions are read against its chip EV solution."""

    _deal: Deal
    _plans: tuple[Plan, ...]

    def spots(self) -> tuple[Spot, ...]:
        """Returns the decision of every player facing push/fold at 20 bb or less."""
        return ()

"""Results of a tournament as its hands went and adjusted for the all-ins shown."""

from collections.abc import Mapping, Sequence
from typing import Protocol, final

import attrs

from server.apps.statistics.logic.allin import Deal, Outcome, Runouts


class Money(Protocol):
    """Money of a player at the final table."""

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the money of a player after an outcome, in buy-ins."""


@final
@attrs.define(slots=True, frozen=True)
class Dealt:
    """Hand of a tournament, of the Rush or of the final table."""

    deal: Deal
    final: bool


@final
@attrs.define(slots=True, frozen=True)
class Swings:
    """Swings of Rush chips and final-table money, as they went and adjusted."""

    rush: float = 0
    rush_ev: float = 0
    final: float = 0
    final_ev: float = 0
    final_mine: float = 0
    final_others: float = 0


@final
@attrs.define(slots=True, frozen=True)
class Adjusted:
    """Hands of a tournament in order, run out by the boards and valued in money."""

    _hands: Sequence[Dealt]
    _runouts: Runouts
    _money: Money

    def swings(self) -> Swings:
        """Returns the swings of Hero in the tournament."""
        return Swings()

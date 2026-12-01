"""Stacks of the final tables kept from the uploaded histories."""

from collections.abc import Sequence
from typing import Protocol, final

import attrs

from server.apps.trainer.logic.stacks import Bounds, Table, UnfitStacksError


class Setups(Protocol):
    """Final tables kept from the histories."""

    def tables(self, players: int) -> tuple[Table, ...]:
        """Returns the tables of the players kept, but those all-in from posting."""


class Pick(Protocol):
    """Source of a random choice."""

    def choice[Option](self, options: Sequence[Option], /) -> Option:
        """Returns one of the options."""


@final
@attrs.define(slots=True, frozen=True)
class HistoryStacks:
    """Deals the stacks of a final table kept, Hero at a depth within bounds."""

    _setups: Setups
    _pick: Pick

    def deal(self, players: int, hero: int, bounds: Bounds) -> Table:
        """Returns a kept table of the players with Hero's stack within the bounds."""
        low, high = bounds
        fitting = tuple(
            table
            for table in self._setups.tables(players)
            if low <= table.stacks[hero] / table.big_blind <= high
        )
        if not fitting:
            raise UnfitStacksError(players, hero, bounds)
        return self._pick.choice(fitting)

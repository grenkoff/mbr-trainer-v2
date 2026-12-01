"""Use case that computes the swings of the next tournament waiting."""

from typing import final

import attrs

from server.apps.statistics.logic.adjusted import Adjusted, Deals, Money
from server.apps.statistics.logic.allin import Runouts
from server.apps.statistics.logic.swung import Waiting


@final
@attrs.define(slots=True, frozen=True)
class SwingNext:
    """Computes the swings of one tournament at a time, adjusted for the all-ins."""

    _waiting: Waiting
    _deals: Deals
    _runouts: Runouts
    _money: Money

    def deliver(self) -> bool:
        """Computes and keeps the swings of a tournament waiting; tells if one was."""
        for tournament in self._waiting.stale():
            hands = self._deals.dealt(tournament)
            bounties = self._deals.bounties(tournament)
            adjusted = Adjusted(hands, self._runouts, self._money, bounties)
            swings = adjusted.swings()
            self._waiting.keep(tournament, swings)
            return True
        return False

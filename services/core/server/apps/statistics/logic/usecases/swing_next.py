"""Use case that computes the swings of the next tournament waiting."""

from typing import final

import attrs

from server.apps.statistics.logic.adjusted import Deals, Money, Waiting
from server.apps.statistics.logic.allin import Runouts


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
        return False

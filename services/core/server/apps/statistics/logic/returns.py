"""Returns of the tournaments told without the luck of bounties and all-ins."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.tournaments import Tournament
from server.apps.statistics.logic.yields import Finals, Returns


@final
@attrs.define(slots=True, frozen=True)
class Yield:
    """Tournaments filtered, whose returns are told without luck."""

    _tournaments: Sequence[Tournament]

    def returns(self) -> Returns:
        """Returns the mean return with mean bounties, all-ins at EV, without luck."""
        return Returns()

    def finals(self) -> Finals:
        """Returns the mean money at the start of a final table and the luck there."""
        return Finals()

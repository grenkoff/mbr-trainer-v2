"""Money of a player at the final table, in buy-ins."""

from collections.abc import Mapping
from typing import final

import attrs

from server.apps.statistics.logic.allin import Outcome


@final
@attrs.define(slots=True, frozen=True)
class Worth:
    """Prizes of the paid places and the mean bounty, in buy-ins."""

    _prizes: tuple[float, ...] = (4, 3, 2)
    _bounty: float = 0.945

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the prize a player expects, his bounties to come and those won."""
        return 0

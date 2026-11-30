"""Use case that judges Hero's answer to a spot dealt before."""

from typing import final

import attrs

from server.apps.trainer.logic.deals import Deals, Judged, UnknownDealError
from server.apps.trainer.logic.verdict import Answer


@final
@attrs.define(slots=True, frozen=True)
class AnswerSpot:
    """Judges Hero's choice in a spot dealt before."""

    _deals: Deals

    def __call__(self, deal: str, choice: str) -> Judged:
        """Returns the spot with the verdict, or raises for an unknown deal."""
        spots = self._deals.find(deal)
        if not spots:
            raise UnknownDealError(deal)
        return Judged(spots[0], Answer(spots[0], choice).verdict())

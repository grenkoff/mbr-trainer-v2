"""Use case that deals a spot of the settings and keeps it."""

from typing import final

import attrs

from server.apps.trainer.logic.dealing import Dealer
from server.apps.trainer.logic.deals import Deals, Dealt, Kept
from server.apps.trainer.logic.spots import Settings


@final
@attrs.define(slots=True, frozen=True)
class DealSpot:
    """Deals a spot of the settings and keeps it for the answer."""

    _dealer: Dealer
    _deals: Deals

    def __call__(self, settings: Settings) -> Dealt:
        """Returns the spot dealt under the id it is kept by."""
        spot = self._dealer.deal(settings)
        return Dealt(self._deals.keep(Kept(spot, settings)), spot)

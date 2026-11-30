"""Hands of a tournament of histories as the results read them."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Tournaments as Kept
from server.apps.statistics.logic.adjusted import Dealt


@final
@attrs.define(slots=True, frozen=True)
class HistoryDeals:
    """Adapter: the hands of histories with the chips put in and the cards shown."""

    _kept: Kept

    def dealt(self, tournament: str) -> tuple[Dealt, ...]:
        """Returns the hands of a tournament in the order played."""
        return ()

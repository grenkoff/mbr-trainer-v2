"""Spots of push/fold kept in the tables of statistics, and the hands to chart."""

from decimal import Decimal
from typing import final

import attrs

from server.apps.histories.public.tournaments import Tournaments
from server.apps.statistics.logic.charting import Deal, Spot
from server.apps.statistics.logic.leaks import Count, Sift
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class StoredCharts:
    """Tournaments waiting to be charted, and the spots kept, summed up in SQL."""

    def stale(self) -> tuple[str, ...]:
        """Returns the first tournament waiting to be charted, if any."""
        return ()

    def keep(self, tournament: str, spots: tuple[Spot, ...]) -> None:
        """Keeps the spots of a tournament in place of the old ones, no longer waiting."""

    def counts(self, sift: Sift, fields: tuple[str, ...]) -> tuple[Count, ...]:
        """Returns the tallies of Hero and of the opponents by the fields given."""
        return ()

    def worst(self, sift: Sift) -> tuple[Spot, ...]:
        """Returns Hero's costliest spots, the costliest first."""
        return ()

    def waiting(self) -> int:
        """Returns how many tournaments wait to be charted."""
        return 0

    def buyins(self) -> tuple[Decimal, ...]:
        """Returns every buy-in charted, the cheapest first."""
        return ()


@final
@attrs.define(slots=True, frozen=True)
class StaleCharts:
    """Observer: the tournaments of every upload wait to be charted again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the tournaments of the fact as waiting."""


@final
@attrs.define(slots=True, frozen=True)
class HistoryCharts:
    """Adapter: the hands of a tournament of histories as the leaks chart them."""

    _kept: Tournaments

    def dealt(self, tournament: str) -> tuple[Deal, ...]:
        """Returns the hands of a tournament with every position known."""
        return ()

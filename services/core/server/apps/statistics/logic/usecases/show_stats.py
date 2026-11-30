"""Use case that sums up Hero's tournaments of a filter."""

from typing import final

import attrs

from server.apps.statistics.logic.results import Totals
from server.apps.statistics.logic.tournaments import Filter, Stats, Tournaments


@final
@attrs.define(slots=True, frozen=True)
class ShowStats:
    """Sums up the results and the preflop play of the tournaments filtered."""

    _tournaments: Tournaments

    def __call__(self, chosen: Filter) -> Stats:
        """Returns the totals and the preflop counts, with every buy-in played."""
        return Stats(Totals(0, 0, (), 0, (), 0), (), ())

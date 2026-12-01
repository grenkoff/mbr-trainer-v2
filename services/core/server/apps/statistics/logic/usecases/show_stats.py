"""Use case that sums up Hero's tournaments of a filter."""

from typing import final

import attrs

from server.apps.statistics.logic.results import Ledger
from server.apps.statistics.logic.returns import Yield
from server.apps.statistics.logic.stages import Preflop
from server.apps.statistics.logic.swings import Swings
from server.apps.statistics.logic.tournaments import Filter, Stats, Tournaments


@final
@attrs.define(slots=True, frozen=True)
class ShowStats:
    """Sums up the results and the preflop play of the tournaments filtered."""

    _tournaments: Tournaments

    def __call__(self, chosen: Filter) -> Stats:
        """Returns the totals and the preflop counts, with every buy-in played."""
        played = self._tournaments.played()
        kept = [tournament for tournament in played if chosen.keeps(tournament)]
        return Stats(
            totals=Ledger([finish for one in kept for finish in one.finish]).totals(),
            stages=Preflop([seen for one in kept for seen in one.seen]).stages(),
            buyins=tuple(sorted({buyin for one in played for buyin in one.buyin})),
            swings=sum((one.swings for one in kept), Swings()),
            returns=Yield(kept).returns(),
            finals=Yield(kept).finals(),
            curves=Yield(kept).curves(),
        )

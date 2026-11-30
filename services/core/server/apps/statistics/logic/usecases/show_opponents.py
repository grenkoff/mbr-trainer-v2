"""Use case that shows the opponents of the tournaments of a filter."""

from typing import final

import attrs

from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.showing import Showing
from server.apps.statistics.logic.stages import Preflop
from server.apps.statistics.logic.tournaments import Filter, Opponents, Tournaments


@final
@attrs.define(slots=True, frozen=True)
class ShowOpponents:
    """Shows how the opponents play in the tournaments filtered, next to Hero."""

    _tournaments: Tournaments

    def __call__(self, chosen: Filter) -> Opponents:
        """Returns their preflop, Hero's, their decisions, their hands, every buy-in."""
        played = self._tournaments.played()
        kept = [tournament for tournament in played if chosen.keeps(tournament)]
        others = [seen for one in kept for seen in one.others]
        return Opponents(
            theirs=Preflop(others).stages(),
            mine=Preflop([seen for one in kept for seen in one.seen]).stages(),
            rivals=Rivals([rival for one in kept for rival in one.rivals]),
            showing=Showing(others),
            buyins=tuple(sorted({buyin for one in played for buyin in one.buyin})),
        )

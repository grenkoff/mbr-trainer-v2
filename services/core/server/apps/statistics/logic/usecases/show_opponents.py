"""Use case that shows the opponents of the tournaments of a filter."""

from typing import final

import attrs

from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.scouting import Scouting
from server.apps.statistics.logic.showing import Showing
from server.apps.statistics.logic.tournaments import Filter, Opponents


@final
@attrs.define(slots=True, frozen=True)
class ShowOpponents:
    """Shows how the opponents play in the tournaments filtered, next to Hero."""

    _scouting: Scouting

    def __call__(self, chosen: Filter) -> Opponents:
        """Returns their preflop, Hero's, their decisions, their hands, every buy-in."""
        return Opponents(
            theirs=(),
            mine=(),
            rivals=Rivals(()),
            showing=Showing(()),
            buyins=(),
        )

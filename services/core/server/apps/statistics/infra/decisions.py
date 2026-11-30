"""Hero's decisions read through the facades of histories and library."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Tournaments
from server.apps.library.public.solutions import Solutions
from server.apps.statistics.logic.decisions import Scored


@final
@attrs.define(slots=True, frozen=True)
class ScoredDecisions:
    """Adapter: Hero's final-table hands scored against the solutions of library."""

    _tournaments: Tournaments
    _solutions: Solutions

    def scored(self) -> tuple[Scored, ...]:
        """Returns Hero's push/fold decisions of every hand solved."""
        return ()

"""Tournaments summed up through the facades of histories and library."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Tournaments
from server.apps.library.public.solutions import Solutions
from server.apps.statistics.logic.scouting import Digest


@final
@attrs.define(slots=True, frozen=True)
class HistoryDigests:
    """Adapter: a tournament of histories summed up with the solutions of library."""

    _kept: Tournaments
    _solutions: Solutions

    def digest(self, tournament: str) -> Digest:
        """Returns the opponents and Hero's decisions of a tournament summed up."""
        return Digest()

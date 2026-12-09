"""Tournaments of the statistics read from the sums kept of each."""

from typing import final

import attrs

from server.apps.statistics.logic.scouting import Scouting
from server.apps.statistics.logic.tournaments import Tournament


@final
@attrs.define(slots=True, frozen=True)
class ScoutedTournaments:
    """Adapter: the tournaments of the statistics read from the sums kept of each."""

    _scouting: Scouting

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament summed up, with Hero's preflop and finishes."""
        return tuple(
            Tournament(
                started=one.started,
                buyin=one.buyin,
                finish=one.finish,
                seen=one.mine,
                number=one.number,
            )
            for one in self._scouting.scouted()
        )

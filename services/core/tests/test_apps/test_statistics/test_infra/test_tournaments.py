"""Tests of the tournaments of the statistics read from the sums kept of each."""

from typing import final

import attrs

from server.apps.statistics.infra.tournaments import ScoutedTournaments
from server.apps.statistics.logic.scouting import Scouted
from tests.test_apps.test_statistics.scouted import FINISH, NUMBER, SCOUTED


@final
@attrs.define(slots=True, frozen=True)
class _Kept:
    """The sums kept of one tournament, in memory."""

    def scouted(self) -> tuple[Scouted, ...]:
        """Returns the tournament of October summed up."""
        return (SCOUTED,)


def test_tournaments_are_read_from_the_sums_kept() -> None:
    played = ScoutedTournaments(_Kept()).played()

    finished = [(one.number, one.finish) for one in played]
    assert finished == [(NUMBER, (FINISH,))]
    assert [one.seen for one in played] == [SCOUTED.mine]

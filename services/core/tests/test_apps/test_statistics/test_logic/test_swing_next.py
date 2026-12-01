"""Tests of the use case that computes the swings of the tournaments waiting."""

from typing import final

import attrs

from server.apps.statistics.logic.swings import Dealt, Swings
from server.apps.statistics.logic.usecases.swing_next import SwingNext
from tests.test_apps.test_statistics import fixed


@final
@attrs.define(slots=True, frozen=True)
class _Waiting:
    """One tournament waiting, and the swings kept in a list."""

    kept: list[tuple[str, Swings]]

    def stale(self) -> tuple[str, ...]:
        """Returns the tournament until its swings are kept."""
        return () if self.kept else ('7',)

    def keep(self, tournament: str, swings: Swings) -> None:
        """Keeps the swings in the list."""
        self.kept.append((tournament, swings))


@final
@attrs.define(slots=True, frozen=True)
class _Deals:
    """Tournament where Hero busts a player at the end of the Rush, and its bounty."""

    def dealt(self, tournament: str) -> tuple[Dealt, ...]:
        """Returns the hands."""
        return fixed.ending()

    def bounties(self, tournament: str) -> tuple[float, ...]:
        """Returns the bounty of one envelope."""
        return (1.0,)


def test_tournament_waiting_is_swung_once() -> None:
    waiting = _Waiting([])
    swinging = SwingNext(waiting, _Deals(), fixed.BOARDS, fixed.Chips())

    delivered = [swinging.deliver(), swinging.deliver()]

    assert delivered == [True, False]
    assert [swings.knockouts_rush for _, swings in waiting.kept] == [1]

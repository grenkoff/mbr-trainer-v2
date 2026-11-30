"""Tests of the use case that computes the swings of the tournaments waiting."""

from collections.abc import Mapping, Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.adjusted import Dealt, Swings
from server.apps.statistics.logic.allin import Deal, Outcome, Ranked
from server.apps.statistics.logic.usecases.swing_next import SwingNext

_HERO: Final = 'Hero'
_VILLAIN: Final = 'v1'
_FOLD: Final = Swings(rush=-100, rush_ev=-100)
_FOLDED: Final = Deal(
    stacks={_HERO: 1000, _VILLAIN: 1000},
    put={_HERO: 100, _VILLAIN: 200},
    live=(_VILLAIN,),
    shown={},
    board=(),
    last='PRE',
    collected={_VILLAIN: 300},
)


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
    """Tournament of one Rush hand Hero folded."""

    def dealt(self, tournament: str) -> tuple[Dealt, ...]:
        """Returns the hand."""
        return (Dealt(_FOLDED, final=False),)


@final
@attrs.define(slots=True, frozen=True)
class _Boards:
    """Run-outs that never come, as nothing is shown."""

    def outcomes(
        self,
        holes: Sequence[tuple[str, ...]],
        board: Sequence[str],
    ) -> Ranked:
        """Returns no outcome."""
        return ()


@final
@attrs.define(slots=True, frozen=True)
class _Money:
    """Money of nobody."""

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns nothing."""
        return 0


def test_tournament_waiting_is_swung_once() -> None:
    waiting = _Waiting([])
    swinging = SwingNext(waiting, _Deals(), _Boards(), _Money())

    delivered = [swinging.deliver(), swinging.deliver()]

    assert delivered == [True, False]
    assert waiting.kept == [('7', _FOLD)]

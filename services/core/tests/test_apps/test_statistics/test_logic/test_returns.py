"""Tests of the returns of tournaments told without luck."""

import datetime as dt
from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.returns import Yield
from server.apps.statistics.logic.swings import Swings
from server.apps.statistics.logic.tournaments import Tournament
from server.apps.statistics.logic.yields import Finals
from tests.test_apps.test_statistics import moves

_STARTED: Final = dt.datetime(2026, 10, 18, 19, tzinfo=dt.UTC)
_BUYIN: Final = Decimal(25)
_FINAL: Final = Seen(final=True, position='BTN', depth=10, moves=())
_REACHED: Final = Swings(
    rush_ev=100,
    final=1,
    final_ev=0.5,
    start=2,
    luck_mine=0.25,
    knockouts_rush=1,
    knockouts_rush_ev=0.5,
)


def _tournament(place: int, seen: Seen, swings: Swings) -> Tournament:
    """Returns a tournament summed up with one hand and its swings."""
    finish = Finish('1', _STARTED, _BUYIN, place, Decimal(0), final=seen.final)
    return Tournament(_STARTED, (_BUYIN,), (finish,), (seen,), swings=swings)


_TOURNAMENTS: Final = (
    _tournament(4, _FINAL, _REACHED),
    _tournament(18, moves.hand(), Swings(rush_ev=-1000)),
    Tournament(_STARTED, (), (), (_FINAL,), swings=Swings(start=5)),
)


def test_returns_are_told_without_luck() -> None:
    returns = Yield(_TOURNAMENTS).returns()

    assert returns.mean == pytest.approx((0.9725, 1.9725))
    assert returns.expected == pytest.approx((0.48625, 1.48625))
    assert returns.luckless == pytest.approx((-0.00775, 0.99225))


def test_final_tables_tell_their_start_and_luck() -> None:
    assert Yield(_TOURNAMENTS).finals() == Finals(3.5, 0.125, 0)

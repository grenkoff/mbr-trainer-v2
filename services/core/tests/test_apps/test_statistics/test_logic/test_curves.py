"""Tests of the results of the tournaments summed as they went."""

import datetime as dt
from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.returns import Yield
from server.apps.statistics.logic.swings import Swings
from server.apps.statistics.logic.tournaments import Tournament

_BUYIN: Final = Decimal(25)


def _tournament(day: int, received: int, swings: Swings) -> Tournament:
    """Returns a tournament of a day of October with its money and swings."""
    started = dt.datetime(2026, 10, day, tzinfo=dt.UTC)
    finish = Finish('1', started, _BUYIN, 4, Decimal(received), final=True)
    return Tournament(started, (_BUYIN,), (finish,), (), swings=swings)


_EARLIER: Final = _tournament(
    1,
    50,
    Swings(
        rush=100,
        rush_ev=-50,
        final=0.25,
        final_ev=0.5,
        start=0.5,
        knockouts_rush=1,
        knockouts_rush_ev=2,
    ),
)
_LATER: Final = _tournament(2, 0, Swings(rush=-200, rush_ev=30))
_UNSUMMED: Final = Tournament(_EARLIER.started, (), (), (), swings=Swings(rush=7))
_PLAYED: Final = (_LATER, _UNSUMMED, _EARLIER)
_RUSH: Final = (0, 100, -100)
_RUSH_EV: Final = (0, -50, -20)


def test_money_is_summed_four_ways_as_played() -> None:
    money = Yield(_PLAYED).curves().money

    assert list(money) == [
        pytest.approx((0, 1, 0)),
        pytest.approx((0, 0.695, -0.305)),
        pytest.approx((0, 1.89, 0.89)),
        pytest.approx((0, 2.264, 2.2116)),
    ]


def test_rush_chips_are_summed_as_won_and_at_ev() -> None:
    rush = Yield(_PLAYED).curves().rush

    assert rush == (_RUSH, _RUSH_EV)


def test_no_tournament_draws_no_curve() -> None:
    assert Yield((_UNSUMMED,)).curves().money == ()

"""Tests of the use case that sums up the tournaments of a filter."""

import datetime as dt
from decimal import Decimal
from typing import Final, final

import attrs
import pytest

from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.swings import Swings
from server.apps.statistics.logic.tournaments import Filter, Tournament
from server.apps.statistics.logic.usecases.show_stats import ShowStats
from tests.test_apps.test_statistics import moves

_OCTOBER: Final = dt.datetime(2026, 10, 18, 19, tzinfo=dt.UTC)
_NOVEMBER: Final = dt.datetime(2026, 11, 2, 19, tzinfo=dt.UTC)
_TWENTY_FIVE: Final = Decimal(25)
_LATER: Final = Filter(first=dt.date(2026, 11, 1))


@final
@attrs.define(slots=True, frozen=True)
class _Played:
    """Tournaments of October at $25, summed up, and of November at $10."""

    def played(self) -> tuple[Tournament, ...]:
        """Returns both tournaments."""
        finish = Finish('1', _OCTOBER, _TWENTY_FIVE, 2, Decimal(75), final=True)
        seen = moves.hand(moves.hero(moves.RAISE))
        return (
            Tournament(
                _OCTOBER,
                (_TWENTY_FIVE,),
                (finish,),
                (seen,),
                swings=Swings(rush=100, final_ev=0.5),
            ),
            Tournament(
                _NOVEMBER,
                (Decimal(10),),
                (),
                (seen, seen),
                swings=Swings(rush=50),
            ),
        )


def test_every_tournament_counts_without_a_filter() -> None:
    stats = ShowStats(_Played())(Filter())

    assert stats.totals.tournaments == 1
    assert stats.stages[0].total[moves.HANDS] == 3
    assert stats.buyins == (Decimal(10), _TWENTY_FIVE)


def test_filter_keeps_the_days_asked_for() -> None:
    chosen = Filter(first=dt.date(2026, 11, 1))

    november = ShowStats(_Played())(chosen)

    assert november.totals.tournaments == 0
    assert november.stages[0].total[moves.HANDS] == 2


def test_swings_filtered_add_up() -> None:
    every = ShowStats(_Played())(Filter())
    november = ShowStats(_Played())(_LATER)

    assert every.swings == Swings(rush=150, final_ev=0.5)
    assert november.swings == Swings(rush=50)


def test_returns_filtered_are_told_without_luck() -> None:
    stats = ShowStats(_Played())(Filter())

    assert stats.returns.mean == pytest.approx((-1, 0))


def test_filter_keeps_the_buyin_asked_for() -> None:
    dear = ShowStats(_Played())(Filter(buyin=(_TWENTY_FIVE,)))

    assert dear.totals.tournaments == 1
    assert dear.stages[0].total[moves.HANDS] == 1

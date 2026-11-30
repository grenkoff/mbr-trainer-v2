"""Tests of the use case that sums up the tournaments of a filter."""

import datetime as dt
from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.tournaments import Filter, Tournament
from server.apps.statistics.logic.usecases.show_stats import ShowStats
from tests.test_apps.test_statistics import moves

_OCTOBER: Final = dt.datetime(2026, 10, 18, 19, tzinfo=dt.UTC)
_NOVEMBER: Final = dt.datetime(2026, 11, 2, 19, tzinfo=dt.UTC)
_TWENTY_FIVE: Final = Decimal(25)


@final
@attrs.define(slots=True, frozen=True)
class _Played:
    """Tournaments of October at $25, summed up, and of November at $10."""

    def played(self) -> tuple[Tournament, ...]:
        """Returns both tournaments."""
        finish = Finish('1', _OCTOBER, _TWENTY_FIVE, 2, Decimal(75), final=True)
        seen = moves.hand(moves.hero(moves.RAISE))
        return (
            Tournament(_OCTOBER, (_TWENTY_FIVE,), (finish,), (seen,)),
            Tournament(_NOVEMBER, (Decimal(10),), (), (seen, seen)),
        )


def test_every_tournament_counts_without_a_filter() -> None:
    stats = ShowStats(_Played())(Filter())

    assert stats.totals.tournaments == 1
    assert stats.stages[0].total[moves.HANDS] == 3
    assert stats.buyins == (Decimal(10), _TWENTY_FIVE)


def test_filter_keeps_the_days_and_the_buyin_asked_for() -> None:
    november = ShowStats(_Played())(Filter(first=dt.date(2026, 11, 1)))
    dear = ShowStats(_Played())(Filter(buyin=(_TWENTY_FIVE,)))

    assert (november.totals.tournaments, november.stages[0].total[moves.HANDS]) == (0, 2)
    assert (dear.totals.tournaments, dear.stages[0].total[moves.HANDS]) == (1, 1)

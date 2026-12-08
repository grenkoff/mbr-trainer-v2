"""Tests of the use case that shows the opponents of the tournaments of a filter."""

import datetime as dt
from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.statistics.logic.scouting import Scouted
from server.apps.statistics.logic.showing import Sight
from server.apps.statistics.logic.tournaments import Filter
from server.apps.statistics.logic.usecases.show_opponents import ShowOpponents
from tests.test_apps.test_statistics import moves
from tests.test_apps.test_statistics.scouted import SCOUTED, TWENTY_FIVE

_NOVEMBER: Final = dt.datetime(2026, 11, 2, 19, tzinfo=dt.UTC)


@final
@attrs.define(slots=True, frozen=True)
class _Scouts:
    """Tournaments of October at $25 and of November at $10, summed up."""

    def scouted(self) -> tuple[Scouted, ...]:
        """Returns both tournaments."""
        november = Scouted(
            _NOVEMBER,
            (Decimal(10),),
            theirs=SCOUTED.theirs,
            shown=SCOUTED.shown,
        )
        return (SCOUTED, november)


def test_opponents_filtered_are_shown() -> None:
    opponents = ShowOpponents(_Scouts())(Filter(buyin=(TWENTY_FIVE,)))

    called = opponents.showing.counts(Sight(final=True, kind='call'))
    assert opponents.buyins == (Decimal(10), TWENTY_FIVE)
    assert opponents.theirs[0].total[moves.HANDS] == 1
    assert opponents.mine[0].total[moves.HANDS] == 1
    assert [line.label for line in opponents.rivals.positions()] == ['BTN', 'Все']
    assert sum(called) == 1

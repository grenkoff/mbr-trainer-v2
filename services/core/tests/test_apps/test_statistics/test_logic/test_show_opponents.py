"""Tests of the use case that shows the opponents of the tournaments of a filter."""

import datetime as dt
from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import Choice, Scored
from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.showing import Sight
from server.apps.statistics.logic.tournaments import Filter, Tournament
from server.apps.statistics.logic.usecases.show_opponents import ShowOpponents
from tests.test_apps.test_statistics import moves

_OCTOBER: Final = dt.datetime(2026, 10, 18, 19, tzinfo=dt.UTC)
_NOVEMBER: Final = dt.datetime(2026, 11, 2, 19, tzinfo=dt.UTC)
_TWENTY_FIVE: Final = Decimal(25)
_EVEN: Final = tuple(0.5 for _ in range(169))
_SHOVED: Final = moves.hero(moves.RAISE, all_in=True)
_CALLED: Final = (_SHOVED, moves.villain(moves.CALL))
_VILLAIN: Final = Seen(
    final=True,
    position='BB',
    depth=7,
    moves=_CALLED,
    player='v1',
    cards=('9s', '9c'),
)
_RIVAL: Final = Scored(
    hand='BR1',
    played_at=_OCTOBER,
    players=6,
    position='BTN',
    kind='open',
    depth=9,
    answer='play',
    cards=('Ah', 'Kh'),
    choice=Choice((0,), _EVEN, _EVEN, 0.25),
)


@final
@attrs.define(slots=True, frozen=True)
class _Played:
    """Tournaments of October at $25 and of November at $10, with opponents."""

    def played(self) -> tuple[Tournament, ...]:
        """Returns both tournaments."""
        seen = (moves.hand(moves.hero(moves.RAISE)),)
        return (
            Tournament(_OCTOBER, (_TWENTY_FIVE,), (), seen, (_VILLAIN,), (_RIVAL,)),
            Tournament(_NOVEMBER, (Decimal(10),), (), (), (_VILLAIN,)),
        )


def test_opponents_filtered_are_shown() -> None:
    opponents = ShowOpponents(_Played())(Filter(buyin=(_TWENTY_FIVE,)))

    called = opponents.showing.counts(Sight(final=True, kind='call'))
    assert opponents.buyins == (Decimal(10), _TWENTY_FIVE)
    assert opponents.theirs[0].total[moves.HANDS] == 1
    assert opponents.mine[0].total[moves.HANDS] == 1
    assert [line.label for line in opponents.rivals.positions()] == ['BTN', 'Все']
    assert sum(called) == 1

"""Final-table hand of three with its chip EV solution, for the tests of leaks."""

import datetime as dt
import itertools
from decimal import Decimal
from typing import Final

from server.apps.statistics.logic.charting import Deal
from server.apps.statistics.logic.decisions import Choice, Plan, Table
from server.apps.statistics.logic.preflop import Move
from tests.test_apps.test_statistics import moves

_CLASSES: Final = 169
_KEYS: Final = (
    (0,),
    (1,),
    (2,),
    (0, 1),
    (0, 2),
    (1, 2),
)
_GAINS: Final = (3.0, 3.5, *itertools.repeat(3.0, _CLASSES - 2))
_HALF: Final = (0.5,) * _CLASSES
PLAN: Final = Plan(
    (0, 1, 2),
    tuple(Choice(key, _HALF, _GAINS, 3.2) for key in _KEYS),
    forced=False,
)
_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
SHOVED: Final = moves.villain(moves.RAISE, all_in=True)
CALLED: Final = (SHOVED, moves.hero(moves.FOLD), moves.other(moves.CALL))


def deal(*played: Move, big_blind: int = 300) -> Deal:
    """Returns a final-table hand of three: v1 on the button, Hero and v2 behind."""
    seats = (('v1', 9000), ('Hero', 6000), ('v2', 3000))
    return Deal(
        tournament='200000001',
        final=True,
        buyin=Decimal(25),
        small_blind=big_blind // 2,
        ante=0,
        table=Table('BR1', _MOMENT, big_blind, seats, played, ()),
        cards=(('Hero', ('Ah', 'Kh')), ('v2', ('Qs', 'Qd'))),
    )

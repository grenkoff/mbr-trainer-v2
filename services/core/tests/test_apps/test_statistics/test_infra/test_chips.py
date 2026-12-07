"""Tests of the chip EV model of the extension that solves push/fold."""

import datetime as dt
from decimal import Decimal

import pytest

from server.apps.statistics.infra.chips import SolverChips
from server.apps.statistics.logic.charting import Deal
from server.apps.statistics.logic.decisions import Table


def _heads_up(small: int) -> Deal:
    """Returns a heads-up hand at 300 big blind: the small blind with its stack."""
    moment = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
    return Deal(
        tournament='1',
        final=True,
        buyin=Decimal(1),
        small_blind=150,
        ante=0,
        table=Table('BR1', moment, 300, (('v1', small), ('Hero', 3000)), (), ()),
        cards=(),
    )


def test_chip_ev_values_are_in_big_blinds() -> None:
    plans = SolverChips(2).plans((_heads_up(3000), _heads_up(4500)))

    first = plans[0][0]
    assert first.seats == (0, 1)
    assert [choice.key for choice in first.choices] == [(0,), (0, 1)]
    assert first.choices[0].fold == pytest.approx(9.5)
    assert plans[1][0].choices[0].fold == pytest.approx(14.5)


def test_table_with_a_player_all_in_from_posting_is_not_solved() -> None:
    assert SolverChips(1).plans((_heads_up(150),)) == ((),)

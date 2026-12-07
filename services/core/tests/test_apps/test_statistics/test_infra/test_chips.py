"""Tests of the chip EV model of the extension that solves push/fold."""

import datetime as dt
from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.infra.chips import SolverChips
from server.apps.statistics.logic.charting import Deal
from server.apps.statistics.logic.decisions import Table

_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)


def _heads_up(small: int) -> Deal:
    """Returns a heads-up hand at 300 big blind: the small blind with its stack."""
    seats = (('v1', small), ('Hero', 3000))
    return Deal(
        tournament='1',
        final=True,
        buyin=Decimal(1),
        small_blind=150,
        ante=0,
        table=Table('BR1', _MOMENT, 300, seats, (), ()),
        cards=(),
    )


def test_chip_ev_values_are_in_big_blinds() -> None:
    deals = (_heads_up(3000), _heads_up(4500))

    first, second = SolverChips(2).plans(deals)

    plan = first[0]
    assert plan.seats == (0, 1)
    assert [choice.key for choice in plan.choices] == [(0,), (0, 1)]
    assert plan.choices[0].fold == pytest.approx(9.5)
    assert second[0].choices[0].fold == pytest.approx(14.5)


def test_all_in_from_posting_is_not_solved() -> None:
    assert SolverChips(1).plans((_heads_up(150),)) == ((),)

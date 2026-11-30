"""Tests of the results of Hero's tournaments."""

import datetime as dt
import statistics
from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.logic.results import Finish, Ledger

_START: Final = dt.datetime(2026, 10, 18, 19, 0, tzinfo=dt.UTC)
_BUYIN: Final = Decimal(25)


def _finish(place: int, received: str, *, final: bool) -> Finish:
    """Returns a tournament of $25 Hero ended at a place with the money given."""
    return Finish('200000001', _START, _BUYIN, place, Decimal(received), final=final)


def test_finish_returns_its_money_over_the_buyin() -> None:
    finish = _finish(2, '75.6', final=True)

    assert finish.roi() == pytest.approx(75.6 / 25 - 1)
    assert finish.bounties() == pytest.approx(0.6 / 25)


def test_results_sum_up_the_tournaments() -> None:
    finishes = (
        _finish(1, '110', final=True),
        _finish(5, '5', final=True),
        _finish(12, '0', final=False),
    )

    totals = Ledger(finishes).totals()

    assert (totals.tournaments, totals.final_tables, totals.paid) == (3, 2, 1)
    assert totals.places == ((1, 1), (5, 1), (12, 1))
    returns = (3.4, -0.8, -1)
    error = statistics.stdev(returns) / 3**0.5
    assert totals.roi == pytest.approx((statistics.mean(returns), error))
    assert totals.bounties == pytest.approx(10 / 25 + 5 / 25)


@pytest.mark.parametrize(
    ('finishes', 'roi'),
    [
        ((), ()),
        ((_finish(3, '50', final=True),), (1, 0)),
    ],
)
def test_return_needs_a_tournament(
    finishes: tuple[Finish, ...],
    roi: tuple[float, ...],
) -> None:
    assert Ledger(finishes).totals().roi == pytest.approx(roi)

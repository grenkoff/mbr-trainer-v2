"""Tests of the results of a tournament adjusted for the all-ins shown."""

import pytest

from server.apps.statistics.logic.adjusted import Adjusted
from server.apps.statistics.logic.swings import Dealt, Swings
from tests.test_apps.test_statistics import fixed


def test_rush_chips_and_final_money_are_adjusted() -> None:
    rush = fixed.allin(
        {fixed.HERO: 1000, fixed.FIRST: 1000},
        {fixed.HERO: 1000, fixed.FIRST: 1000},
        {fixed.HERO: fixed.QUEENS, fixed.FIRST: fixed.JACKS},
    )
    mine = fixed.allin(
        {fixed.HERO: 2000, fixed.FIRST: 3000, fixed.SECOND: 4000},
        {fixed.HERO: 2000, fixed.FIRST: 2000},
        {fixed.HERO: fixed.ACES, fixed.FIRST: fixed.JACKS},
    )
    others = fixed.allin(
        {fixed.HERO: 1000, fixed.FIRST: 3000, fixed.SECOND: 4000},
        {fixed.FIRST: 3000, fixed.SECOND: 3000},
        {fixed.FIRST: fixed.KINGS, fixed.SECOND: fixed.JACKS},
    )
    hands = (
        Dealt(rush, final=False),
        Dealt(mine, final=True),
        Dealt(others, final=True),
    )

    swings = Adjusted(hands, fixed.BOARDS, fixed.Chips()).swings()

    assert swings == Swings(
        rush=-1000,
        rush_ev=500,
        final=0,
        final_ev=1.75,
        final_mine=1.25,
        final_others=0.5,
        start=-1,
        luck_mine=-2.25,
        luck_others=0.5,
    )


@pytest.mark.parametrize(
    ('bounties', 'paid'),
    [(1.0, (1, 0.75)), (0, (0, 0))],
)
def test_rush_knockouts_are_paid_as_bounties_tell(
    bounties: float,
    paid: tuple[float, float],
) -> None:
    adjusted = Adjusted(fixed.ending(), fixed.BOARDS, fixed.Chips(), (bounties,))

    swings = adjusted.swings()

    assert (swings.knockouts_rush, swings.knockouts_rush_ev) == paid


def test_deepest_knockouts_pay_first() -> None:
    adjusted = Adjusted(fixed.crowded(), fixed.BOARDS, fixed.Chips(), (1.0,))

    assert adjusted.swings().knockouts_rush == 1


def test_final_knockouts_explain_bounties() -> None:
    adjusted = Adjusted(fixed.explained(), fixed.BOARDS, fixed.Chips(), (0.5,))

    assert adjusted.swings().knockouts_rush == 0


def test_final_table_tells_knockouts_and_luck() -> None:
    hand = fixed.allin(
        {fixed.HERO: 5000, fixed.FIRST: 1000, fixed.SECOND: 4000},
        {fixed.HERO: 1000, fixed.FIRST: 1000},
        {fixed.HERO: fixed.TENS, fixed.FIRST: fixed.JACKS},
    )
    dealt = (Dealt(hand, final=True),)

    swings = Adjusted(dealt, fixed.BOARDS, fixed.Chips()).swings()

    assert (swings.start, swings.knockouts) == (2, 1)
    assert (swings.luck_mine, swings.luck_others) == (0.75, 0)

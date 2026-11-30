"""Tests of the money of a player at the final table."""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

import pytest

from server.apps.statistics.logic.allin import Outcome, Shares
from server.apps.statistics.logic.worth import Worth

_HERO: Final = 'Hero'
_FIRST: Final = 'a'
_SECOND: Final = 'b'
_THIRD: Final = 'c'
_NONE: Final[Mapping[str, Shares]] = MappingProxyType({})
_HALF: Final = 0.5


def test_money_is_the_prize_with_bounties_to_come() -> None:
    stacks = {_HERO: 5000, _FIRST: 3000, _SECOND: 2000}

    money = Worth().money(_HERO, stacks, Outcome(1, stacks, _NONE))

    assert money == pytest.approx(3.339285714285714 + 0.945)


def test_knockouts_of_the_hand_add_their_shares() -> None:
    before = {_HERO: 4000, _FIRST: 3000, _SECOND: 1500, _THIRD: 1500}
    after = {_HERO: 6000, _FIRST: 4000, _SECOND: 0, _THIRD: 0}
    halves = ((_HERO, _HALF), (_FIRST, _HALF))
    knockouts = {_SECOND: ((_HERO, 1),), _THIRD: halves}

    money = Worth().money(_HERO, before, Outcome(1, after, knockouts))

    assert money == pytest.approx(3.6 + 0.567 + 1.5 * 0.945)


@pytest.mark.parametrize(('chips', 'prize'), [(2000, 2), (500, 0)])
def test_players_busted_together_finish_by_stacks(chips: int, prize: int) -> None:
    before = {_HERO: chips, _FIRST: 5000, _SECOND: 1000, _THIRD: 3000}
    after = {_HERO: 0, _FIRST: 6000, _SECOND: 0, _THIRD: 4000}

    money = Worth().money(_HERO, before, Outcome(1, after, _NONE))

    assert money == prize


def test_player_left_with_a_chip_is_not_busted() -> None:
    before = {_HERO: 2000, _FIRST: 5000, _SECOND: 3000}
    after = {_HERO: 0, _FIRST: 9999, _SECOND: 1}

    money = Worth().money(_HERO, before, Outcome(1, after, _NONE))

    assert money == 2

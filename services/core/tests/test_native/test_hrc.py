"""Tests of the tables of the HRC model in the Rust extension module."""

from typing import Final

import pytest
from solver import HrcTable

_PRIZES: Final = (4, 3, 2)
_BOUNTY: Final = (0.945, True)
_LEVEL: Final = (700, 1400, 175)


def test_hrc_table_keeps_the_preflop_order() -> None:
    table = HrcTable((12000, 8000, 7000), (600, 1200, 150), _PRIZES, _BOUNTY)

    seats, decisions = table()

    assert seats == [0, 1, 2]
    assert decisions[1][0] == [1]


def test_forced_player_is_seated_first() -> None:
    table = HrcTable((20000, 6000, 800, 9000), _LEVEL, _PRIZES, _BOUNTY)

    seats, _ = table()

    assert seats == [2, 0, 1, 3]


def test_two_forced_players_are_refused() -> None:
    table = HrcTable((20000, 100, 800, 9000), _LEVEL, _PRIZES, _BOUNTY)

    with pytest.raises(ValueError, match='all-in from posting'):
        table()

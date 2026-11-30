"""Tests of the HRC model of the Rust extension as library solves with it."""

from typing import Final

import pytest

from server.apps.library.infra.engine import HrcEngine
from server.apps.library.logic.queue import Claim, UnsolvableSetupError

_ENGINE: Final = HrcEngine((4, 3, 2), 0.945)


def test_engine_solves_a_heads_up_set_up() -> None:
    claim = Claim(job='job', stacks=(9000, 6000), blinds=(600, 1200, 150))

    solved = _ENGINE.solve(claim)

    assert (solved.seats, solved.keys) == ((0, 1), ((0,), (0, 1)))
    assert len(solved.plays[0]) == len(solved.gains[1]) == 169
    assert solved.folds[0] > 0


def test_engine_refuses_two_players_all_in_from_posting() -> None:
    claim = Claim(job='job', stacks=(20000, 100, 800, 9000), blinds=(700, 1400, 175))

    with pytest.raises(UnsolvableSetupError):
        _ENGINE.solve(claim)

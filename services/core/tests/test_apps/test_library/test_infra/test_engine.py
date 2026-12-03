"""Tests of the HRC model of the Rust extension as library solves with it."""

from pathlib import Path
from typing import Final

import pytest
from django.conf import settings

from server.apps.library.infra.engine import (
    HrcEngine,
    OutcomeFiles,
    Overcalling,
    PushFold,
)
from server.apps.library.logic.queue import Claim, UnsolvableSetupError

_ENGINE: Final = HrcEngine((4, 3, 2), 0.945, PushFold())
_LEVEL: Final = (600, 1200, 150)
_HEADS_UP: Final = Claim(
    job='job',
    stacks=(9000, 6000),
    blinds=_LEVEL,
    variant='hrc-nooc',
)
_FORCED: Final = (20000, 100, 800, 9000)


def test_engine_solves_a_heads_up_set_up() -> None:
    solved = _ENGINE.solve(_HEADS_UP)

    assert solved.seats == (0, 1)
    assert solved.keys == ((0,), (0, 1))
    shove, call = solved.plays[0], solved.gains[1]
    assert len(shove) == len(call) == 169
    assert solved.folds == pytest.approx((4.062539, 3.611647), abs=1e-3)


@pytest.mark.timeout(60)
def test_engine_solves_overcalls_of_three_players() -> None:
    tables = OutcomeFiles(Path(settings.SOLVER_OUTCOMES)).tables()
    engine = HrcEngine((4, 3, 2), 0.945, Overcalling(tables))
    claim = Claim(
        job='job',
        stacks=(12000, 8000, 7000),
        blinds=_LEVEL,
        variant='hrc',
    )

    solved = engine.solve(claim)

    assert solved.keys[-1] == (0, 1, 2)


def test_two_forced_players_are_refused() -> None:
    claim = Claim(
        job='job',
        stacks=_FORCED,
        blinds=(700, 1400, 175),
        variant='hrc-nooc',
    )

    with pytest.raises(UnsolvableSetupError, match='all-in from posting'):
        _ENGINE.solve(claim)

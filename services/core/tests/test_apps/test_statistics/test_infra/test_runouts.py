"""Tests of the run-outs of shown hands by the extension module."""

from typing import Final

import pytest

from server.apps.statistics.infra.runouts import SolverRunouts

_BEATEN: Final = ((0, 1), (1, 0))
_CHANCES: Final = (42 / 44, 2 / 44)


def test_turn_runs_out_over_every_river() -> None:
    holes = [('Ah', 'Ad'), ('Ks', 'Kc')]

    outcomes = SolverRunouts().outcomes(holes, ('2c', '7d', '9h', 'Js'))

    chances = [chance for _, chance in outcomes]
    assert tuple(tuple(beaten) for beaten, _ in outcomes) == _BEATEN
    assert chances == pytest.approx(_CHANCES)

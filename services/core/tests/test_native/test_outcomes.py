"""Tests of the outcome tables of all-ins that the image of core carries."""

from pathlib import Path
from typing import Final

from django.conf import settings
from solver import Outcomes

_CELLS: Final = 169**3
_FLOAT: Final = 4
_DOUBLE: Final = 8
_SHIFTS: Final = 169 * 169 * 13


def test_outcomes_lay_out_dead_cards_of_every_two_classes() -> None:
    equities, ties = Outcomes(1, 1, 1).dead()

    assert len(equities) == _SHIFTS * _DOUBLE
    assert len(ties) == _SHIFTS * _DOUBLE


def test_image_carries_the_dead_cards() -> None:
    dead = Path(settings.SOLVER_OUTCOMES) / 'dead_169.f32'

    assert dead.is_file()
    assert dead.stat().st_size == 2 * _SHIFTS * _FLOAT


def test_image_carries_the_outcome_tables() -> None:
    tables = Path(settings.SOLVER_OUTCOMES)
    orders = tables / 'equity3.f32'
    ties = tables / 'equity3_ties.f32'

    assert orders.is_file()
    assert ties.is_file()
    assert orders.stat().st_size == _CELLS * _FLOAT
    assert ties.stat().st_size == 3 * _CELLS * _FLOAT

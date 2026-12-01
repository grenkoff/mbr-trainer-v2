"""Tests of the outcome tables of 3-way all-ins that the image of core carries."""

from pathlib import Path
from typing import Final

from django.conf import settings

_CELLS: Final = 169**3
_FLOAT: Final = 4


def test_image_carries_the_outcome_tables() -> None:
    tables = Path(settings.SOLVER_OUTCOMES)
    orders = tables / 'equity3.f32'
    ties = tables / 'equity3_ties.f32'

    assert orders.is_file()
    assert ties.is_file()
    assert orders.stat().st_size == _CELLS * _FLOAT
    assert ties.stat().st_size == 3 * _CELLS * _FLOAT

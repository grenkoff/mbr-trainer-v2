"""Hands shown on the grid, shaded by how often each class turns up per combo."""

import itertools
import math
from collections.abc import Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.classes import CLASSES, Cell
from server.apps.statistics.views.errors import SHADES

type Square = tuple[str, str, int]

_SIDE: Final = 13
_STEPS: Final = len(SHADES) - 1


@final
@attrs.define(slots=True, frozen=True)
class Heat:
    """Counts of the 169 classes, each shaded by its rate against the top one."""

    _counts: Sequence[int]

    def rows(self) -> list[tuple[Square, ...]]:
        """Returns the rows of the grid: every class, its shade and its count."""
        squares = map(self._square, CLASSES)
        return list(itertools.batched(squares, _SIDE, strict=True))

    def _square(self, index: int) -> Square:
        """Returns a class of the grid: its label, its shade and its count."""
        share = self._rate(index) / self._top()
        step = math.ceil(share * _STEPS)
        return (Cell(index).label(), SHADES[step], self._counts[index])

    def _rate(self, index: int) -> float:
        """Returns how many times a class was shown per combo of it."""
        return self._counts[index] / Cell(index).combos()

    def _top(self) -> float:
        """Returns the highest rate of a class, or one when none was shown."""
        return max(map(self._rate, CLASSES)) or 1

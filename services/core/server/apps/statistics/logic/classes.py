"""Classes of starting hands read from two cards, on the grid of 13 by 13."""

from typing import Final, final

import attrs

_RANKS: Final = 'AKQJT98765432'
_SIDE: Final = 13
_PAIR: Final = 6
_SUITED: Final = 4
_OFFSUIT: Final = 12


@final
@attrs.define(slots=True, frozen=True)
class Holding:
    """Two cards, such as As and Kd."""

    _cards: tuple[str, ...]

    def index(self) -> int:
        """Returns the place of the class on the grid: suited above the diagonal."""
        return 0


@final
@attrs.define(slots=True, frozen=True)
class Cell:
    """Class of starting hands by its place on the grid."""

    _index: int

    def label(self) -> str:
        """Returns the label of the class, such as AKs, AKo or 77."""
        return ''

    def combos(self) -> int:
        """Returns how many combos of two cards the class holds."""
        return 0

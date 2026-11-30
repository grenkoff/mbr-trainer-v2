"""Classes of starting hands read from two cards, on the grid of 13 by 13."""

from typing import Final, final

import attrs

_RANKS: Final = 'AKQJT98765432'
_SIDE: Final = 13
CLASSES: Final = range(_SIDE * _SIDE)
_PAIR: Final = 6
_SUITED: Final = 4
_OFFSUIT: Final = 12
_KINDS: Final = ('o', 's')


@final
@attrs.define(slots=True, frozen=True)
class Holding:
    """Two cards, such as As and Kd."""

    _cards: tuple[str, ...]

    def index(self) -> int:
        """Returns the place of the class on the grid: suited above the diagonal."""
        ranks = [card[0] for card in self._cards]
        high, low = sorted(map(_RANKS.index, ranks))
        suits = {card[1] for card in self._cards}
        if len(suits) == 1:
            return high * _SIDE + low
        return low * _SIDE + high


@final
@attrs.define(slots=True, frozen=True)
class Cell:
    """Class of starting hands by its place on the grid."""

    _index: int

    def label(self) -> str:
        """Returns the label of the class, such as AKs, AKo or 77."""
        row, column = divmod(self._index, _SIDE)
        places = sorted((row, column))
        ranks = ''.join(map(_RANKS.__getitem__, places))
        if row == column:
            return ranks
        return ranks + _KINDS[row < column]

    def combos(self) -> int:
        """Returns how many combos of two cards the class holds."""
        row, column = divmod(self._index, _SIDE)
        if row == column:
            return _PAIR
        return _SUITED if row < column else _OFFSUIT

"""The 169 classes of starting hands on the grid of 13 by 13."""

import itertools
from collections.abc import Iterable
from typing import Final, final

import attrs

_RANKS: Final = 'AKQJT98765432'
_SUITS: Final = 'shdc'
_SIDE: Final = len(_RANKS)
CLASSES: Final = _SIDE * _SIDE


@final
@attrs.define(slots=True, frozen=True)
class Hand:
    """Class of starting hands: pairs on the diagonal, suited above, offsuit below."""

    index: int

    def label(self) -> str:
        """Returns the label of the class, such as `AKs`."""
        high, low = self._ranks()
        if high == low:
            return high + low
        return high + low + self._kind()

    def combos(self) -> tuple[str, ...]:
        """Returns every combo of the class as two cards, such as `As Ks`."""
        return tuple(map(self._combo, self._suits()))

    def _combo(self, suits: tuple[str, str]) -> str:
        """Returns the two cards of the class in the suits, such as `As Kd`."""
        high, low = self._ranks()
        first, second = suits
        return f'{high}{first} {low}{second}'

    def _suits(self) -> Iterable[tuple[str, str]]:
        """Returns the suits of the two cards of every combo."""
        row, column = divmod(self.index, _SIDE)
        if row == column:
            return itertools.combinations(_SUITS, 2)
        if row < column:
            return ((suit, suit) for suit in _SUITS)
        return itertools.permutations(_SUITS, 2)

    def _ranks(self) -> tuple[str, str]:
        """Returns the higher and the lower rank of the class."""
        row, column = divmod(self.index, _SIDE)
        return _RANKS[min(row, column)], _RANKS[max(row, column)]

    def _kind(self) -> str:
        """Returns `s` for a suited class and `o` for an offsuit one."""
        row, column = divmod(self.index, _SIDE)
        return 's' if row < column else 'o'


_GRID: Final = tuple(map(Hand, range(CLASSES)))
WEIGHTS: Final = tuple(len(hand.combos()) for hand in _GRID)

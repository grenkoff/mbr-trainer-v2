"""Difficulties of the trainer: which hands a spot deals."""

from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final, Protocol, final

import attrs

from server.apps.trainer.logic.hands import CLASSES

_CLEAR: Final = 0.1
_SUBTLE: Final = 0.03
_ANY: Final = 100.0


class Difficulty(Protocol):
    """Choice of the hands a spot may deal."""

    def hands(self, gaps: Sequence[float]) -> tuple[int, ...]:
        """Returns the classes to deal, given what a mistake costs with each."""


@final
@attrs.define(slots=True, frozen=True)
class Natural:
    """Strategy: deals every hand, as at the table."""

    def hands(self, gaps: Sequence[float]) -> tuple[int, ...]:
        """Returns every class."""
        return tuple(range(CLASSES))


@final
@attrs.define(slots=True, frozen=True)
class Band:
    """Strategy: deals the hands whose mistake costs from a low to a high bound."""

    _low: float
    _high: float

    def hands(self, gaps: Sequence[float]) -> tuple[int, ...]:
        """Returns the classes whose mistake costs from the low bound to the high."""
        costs = enumerate(gaps)
        return tuple(index for index, gap in costs if self._fits(gap))

    def _fits(self, gap: float) -> bool:
        """Tells whether the mistake costs at least the low bound, below the high."""
        return self._low <= abs(gap) < self._high


DIFFICULTIES: Final[Mapping[str, Difficulty]] = MappingProxyType({
    'natural': Natural(),
    'easy': Band(_CLEAR, _ANY),
    'medium': Band(_SUBTLE, _CLEAR),
    'hard': Band(0, _SUBTLE),
})

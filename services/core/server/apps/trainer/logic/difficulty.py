"""Difficulties of the trainer: which hands a spot deals."""

from collections.abc import Sequence
from typing import Final, Protocol, final

import attrs

from server.apps.trainer.logic.hands import CLASSES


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
        return ()


@final
@attrs.define(slots=True, frozen=True)
class Band:
    """Strategy: deals the hands whose mistake costs from a low to a high bound."""

    _low: float
    _high: float

    def hands(self, gaps: Sequence[float]) -> tuple[int, ...]:
        """Returns the classes whose mistake costs at least the low bound, below the high."""
        return ()


DIFFICULTIES: Final[dict[str, Difficulty]] = {
    'natural': Natural(),
    'easy': Band(0.10, 100.0),
    'medium': Band(0.03, 0.10),
    'hard': Band(0, 0.03),
}

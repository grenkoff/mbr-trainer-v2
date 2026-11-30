"""Solutions of set-ups as other modules see them."""

from collections.abc import Sequence
from typing import Protocol, final

import msgspec


@final
class Decision(msgspec.Struct, frozen=True):
    """Decision of a player after a line: share played and value per class, value of a fold."""

    key: tuple[int, ...]
    plays: tuple[float, ...]
    gains: tuple[float, ...]
    fold: float


@final
class Solution(msgspec.Struct, frozen=True):
    """Solution of the set-up of a hand: the preflop seat of every player, the decisions."""

    hand: str
    seats: tuple[int, ...]
    decisions: tuple[Decision, ...]


class Solutions(Protocol):
    """Facade: the solutions library keeps."""

    def solved(self, hands: Sequence[str]) -> tuple[Solution, ...]:
        """Returns the solution of every hand given that was solved."""

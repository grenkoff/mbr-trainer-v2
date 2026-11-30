"""Solutions of push/fold at a table, as the trainer reads them."""

import math
from typing import Final, Protocol, final

import attrs

from server.apps.trainer.logic.hands import WEIGHTS
from server.apps.trainer.logic.stacks import Table

_COMBOS: Final = sum(WEIGHTS)


@final
@attrs.define(slots=True, frozen=True)
class Decision:
    """Push or call of one player after a line, with its value per class of hands."""

    key: tuple[int, ...]
    plays: tuple[float, ...]
    gains: tuple[float, ...]
    fold: float

    def share(self) -> float:
        """Returns the share of all combos played."""
        return math.sumprod(self.plays, WEIGHTS) / _COMBOS

    def gaps(self) -> tuple[float, ...]:
        """Returns, for every class, how much more playing gains than folding."""
        return tuple(gain - self.fold for gain in self.gains)


@final
@attrs.define(slots=True, frozen=True)
class Solved:
    """Decisions of a table and the preflop seat of every player of the solver."""

    seats: tuple[int, ...]
    decisions: tuple[Decision, ...]

    def seated(self, players: tuple[int, ...]) -> tuple[int, ...]:
        """Returns the preflop seats of players of the solver."""
        return tuple(self.seats[player] for player in players)


class Model(Protocol):
    """Model of the value of the chips that solves push/fold at a table."""

    def solve(self, table: Table) -> Solved:
        """Returns the decisions of every player at the table."""

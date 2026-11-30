"""Hero's push/fold decisions at the final table and the solutions they are scored by."""

import datetime as dt
import math
from typing import Final, final

import attrs

from server.apps.statistics.logic.classes import Cell, Holding
from server.apps.statistics.logic.preflop import Move

PLAY: Final = 'play'
FOLD: Final = 'fold'
_COMBOS: Final = 1326


@final
@attrs.define(slots=True, frozen=True)
class Choice:
    """Decision of the solver after a line: share played and value per class, a fold."""

    key: tuple[int, ...]
    plays: tuple[float, ...]
    gains: tuple[float, ...]
    fold: float


@final
@attrs.define(slots=True, frozen=True)
class Plan:
    """Solution of a set-up: the preflop seat of every player of the solver, choices."""

    seats: tuple[int, ...]
    choices: tuple[Choice, ...]
    forced: bool


@final
@attrs.define(slots=True, frozen=True)
class Table:
    """Final-table hand: its seats and stacks in preflop order, moves, Hero's cards."""

    hand: str
    played_at: dt.datetime
    big_blind: int
    seats: tuple[tuple[str, int], ...]
    moves: tuple[Move, ...]
    cards: tuple[str, ...]


@final
@attrs.define(slots=True, frozen=True)
class Scored:
    """Hero's decision: where, the line, his answer, his cards and the solver's choice."""

    hand: str
    played_at: dt.datetime
    position: str
    kind: str
    depth: float
    answer: str
    cards: tuple[str, ...]
    choice: Choice

    def best(self) -> str:
        """Returns what the solver does with Hero's hand."""
        return PLAY if self.value() > self.choice.fold else FOLD

    def loss(self) -> float:
        """Returns what Hero's answer lost against the best, in buy-ins."""
        if self.answer == self.best():
            return 0
        return abs(self.value() - self.choice.fold)

    def value(self) -> float:
        """Returns the value of playing Hero's hand, in buy-ins."""
        return self.choice.gains[self.cell()]

    def cell(self) -> int:
        """Returns the class of Hero's hand on the grid."""
        return Holding(self.cards).index()

    def label(self) -> str:
        """Returns the label of the class of Hero's hand."""
        return Cell(self.cell()).label()

    def share(self) -> float:
        """Returns the share of all combos the solver plays."""
        weights = [Cell(index).combos() for index in range(len(self.choice.plays))]
        return math.sumprod(self.choice.plays, weights) / _COMBOS

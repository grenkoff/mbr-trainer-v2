"""Hero's push/fold decisions at the final table and the solutions scoring them."""

import datetime as dt
import math
from typing import Final, Protocol, final

import attrs

from server.apps.statistics.logic.classes import CLASSES, Cell, Holding
from server.apps.statistics.logic.preflop import Move

PLAY: Final = 'play'
FOLD: Final = 'fold'
OTHER: Final = 'other'
_COMBOS: Final = 1326
_WEIGHTS: Final = tuple(Cell(index).combos() for index in CLASSES)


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
    """Hero's decision with its seat, line, answer, cards and the solver's choice."""

    hand: str
    played_at: dt.datetime
    players: int
    position: str
    kind: str
    depth: float
    answer: str
    cards: tuple[str, ...]
    choice: Choice

    def judged(self) -> bool:
        """Tells whether the answer is to play or to fold, with the cards known."""
        return bool(self.cards) and self.answer in {PLAY, FOLD}

    def best(self) -> str:
        """Returns what the solver does with Hero's hand."""
        return PLAY if self.gain() > self.choice.fold else FOLD

    def loss(self) -> float:
        """Returns what Hero's answer lost against the best, in buy-ins."""
        if self.answer == self.best():
            return 0
        return abs(self.gain() - self.choice.fold)

    def gain(self) -> float:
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
        return math.sumprod(self.choice.plays, _WEIGHTS) / _COMBOS


@final
@attrs.define(slots=True, frozen=True)
class Sums:
    """Decisions summed up: all, pushes or folds, played, HRC plays, other, shown."""

    scored: int = 0
    decisions: int = 0
    played: int = 0
    hrc: float = 0
    other: int = 0
    shown: int = 0
    folds: int = 0
    loss: float = 0


class Decided(Protocol):
    """Decisions of a kind, a position and a stack, summed up."""

    @property
    def kind(self) -> str:
        """Returns the kind of the decisions."""

    @property
    def position(self) -> str:
        """Returns the position of the decisions."""

    @property
    def depth(self) -> float:
        """Returns the stack in play of the decisions in bb."""

    def sums(self) -> Sums:
        """Returns the sums of the decisions."""


@final
@attrs.define(slots=True, frozen=True)
class Pile:
    """Decisions of one kind, position and bucket of stacks, summed up together."""

    kind: str
    position: str
    depth: float
    summed: Sums

    def sums(self) -> Sums:
        """Returns the sums of the decisions of the pile."""
        return self.summed

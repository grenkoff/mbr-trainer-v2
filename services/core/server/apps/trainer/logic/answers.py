"""Hero's answers, kept with the rating after each."""

import datetime as dt
from collections.abc import Sequence
from typing import Protocol, final

import attrs

from server.apps.trainer.logic.rating import Game, Standing


@final
@attrs.define(slots=True, frozen=True)
class Record:
    """Hero's answer as it is kept: when, where, what and how it was judged."""

    answered_at: dt.datetime
    players: int
    position: str
    kind: str
    difficulty: str
    model: str
    hand: str
    correct: bool
    cost: float
    gap: float

    def game(self) -> Game:
        """Returns the answer as a rated game: won when it cost nothing."""
        return Game(self.players, self.gap, won=not self.cost)


class Answers(Protocol):
    """Hero's answers with the rating after each."""

    def standing(self, players: int) -> Standing:
        """Returns the rating and the answers at a table size."""

    def keep(self, record: Record, rating: float) -> None:
        """Keeps an answer with the rating after it."""

    def times(self) -> frozenset[dt.datetime]:
        """Returns the times of the answers kept."""

    def add(self, records: Sequence[Record]) -> None:
        """Keeps answers to be rated later."""

    def records(self) -> tuple[Record, ...]:
        """Returns every answer kept, in time order."""

    def rate(self, ratings: Sequence[float]) -> None:
        """Rates every answer kept, in time order."""


class Clock(Protocol):
    """Source of the current time."""

    def now(self) -> dt.datetime:
        """Returns the current time."""

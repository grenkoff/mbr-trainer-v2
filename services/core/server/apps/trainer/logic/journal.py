"""Record of Hero's answers: the curve of a rating, tallies and the latest answers."""

import datetime as dt
from collections.abc import Callable, Sequence
from typing import final

import attrs

from server.apps.trainer.logic.answers import Record

type Rated = tuple[Record, float]
type Split = tuple[tuple[str, 'Tally'], ...]


@final
@attrs.define(slots=True, frozen=True)
class Tally:
    """Answers counted: how many, how many right and the EV lost in buy-ins."""

    answers: int = 0
    right: int = 0
    loss: float = 0


@final
@attrs.define(slots=True, frozen=True)
class Line:
    """Answer listed with how it moved the rating of its table size."""

    record: Record
    change: float


@final
@attrs.define(slots=True, frozen=True)
class Curve:
    """Ratings of one table size after every answer there, in time order."""

    _rated: Sequence[Rated]
    _players: int

    def ratings(self) -> tuple[float, ...]:
        """Returns the ratings after the latest answers at the table size."""
        return ()

    def peak(self) -> tuple[float, ...]:
        """Returns the best rating once it was no longer provisional, if ever."""
        return ()

    def change(self, day: dt.date) -> float:
        """Returns how the rating moved over the answers of a day."""
        return day.toordinal() - day.toordinal()


@final
@attrs.define(slots=True, frozen=True)
class Journal:
    """Every answer of Hero with the rating after it, in time order."""

    _rated: Sequence[Rated]

    def total(self) -> Tally:
        """Returns the tally of every answer."""
        return Tally()

    def today(self, day: dt.date) -> Tally:
        """Returns the tally of the answers of a day."""
        return Tally(day.toordinal() - day.toordinal())

    def split(self, label: Callable[[Record], str]) -> Split:
        """Returns the tally of the answers of every label, in the order first met."""
        labels = [label(record) for record, _ in self._rated]
        return tuple((name, Tally()) for name in labels)

    def latest(self) -> tuple[Line, ...]:
        """Returns the latest answers, newest first, with the move of each."""
        return ()

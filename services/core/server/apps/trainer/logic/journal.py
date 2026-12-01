"""Record of Hero's answers: the curve of a rating, tallies and the latest answers."""

import datetime as dt
import math
from collections.abc import Callable, Sequence
from typing import Final, Protocol, final

import attrs

from server.apps.trainer.logic.answers import Record
from server.apps.trainer.logic.rating import Standing

type Rated = tuple[Record, float]
type Split = tuple[tuple[str, 'Tally'], ...]

_CURVE: Final = 300
_LATEST: Final = 50


class Answered(Protocol):
    """Hero's answers kept with the rating after each."""

    def rated(self) -> tuple[Rated, ...]:
        """Returns every answer kept with the rating after it, in time order."""

    def clear(self) -> None:
        """Deletes every answer kept."""


@final
@attrs.define(slots=True, frozen=True)
class Tally:
    """Count of the answers, of the right ones and of the EV lost in buy-ins."""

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
        latest = self._table()[-_CURVE:]
        return tuple(rating for _, rating in latest)

    def peak(self) -> tuple[float, ...]:
        """Returns the best rating once it was no longer provisional, if ever."""
        settled = [
            rating
            for games, (_, rating) in enumerate(self._table(), start=1)
            if not Standing(rating, games).provisional()
        ]
        return (max(settled),) if settled else ()

    def change(self, day: dt.date) -> float:
        """Returns how the rating moved over the answers of a day."""
        table = self._table()
        before = [rating for record, rating in table if _day(record) < day]
        start = before[-1] if before else Standing().rating
        return table[-1][1] - start if table else 0

    def _table(self) -> list[Rated]:
        """Returns the answers at the table size, with their ratings."""
        return [pair for pair in self._rated if pair[0].players == self._players]


@final
@attrs.define(slots=True, frozen=True)
class Journal:
    """Every answer of Hero with the rating after it, in time order."""

    _rated: Sequence[Rated]

    def total(self) -> Tally:
        """Returns the tally of every answer."""
        return _tally(self._records())

    def today(self, day: dt.date) -> Tally:
        """Returns the tally of the answers of a day."""
        records = self._records()
        return _tally([record for record in records if _day(record) == day])

    def split(self, label: Callable[[Record], str]) -> Split:
        """Returns the tally of the answers of every label, in the order first met."""
        records = self._records()
        labels = dict.fromkeys(map(label, records))
        return tuple(
            (name, _tally([record for record in records if label(record) == name]))
            for name in labels
        )

    def latest(self) -> tuple[Line, ...]:
        """Returns the latest answers, newest first, with the move of each."""
        last: dict[int, float] = {}
        lines = []
        for record, rating in self._rated:
            start = last.get(record.players, Standing().rating)
            lines.append(Line(record, rating - start))
            last[record.players] = rating
        return tuple(reversed(lines[-_LATEST:]))

    def _records(self) -> list[Record]:
        """Returns every answer, without its rating."""
        return [record for record, _ in self._rated]


def _day(record: Record) -> dt.date:
    """Returns the day of an answer."""
    return record.answered_at.date()


def _tally(records: Sequence[Record]) -> Tally:
    """Returns how many answers, how many right and the EV they lost."""
    return Tally(
        answers=len(records),
        right=sum(record.correct for record in records),
        loss=math.fsum(record.cost for record in records),
    )

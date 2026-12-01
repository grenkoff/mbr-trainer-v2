"""Results of Hero's tournaments, as their summaries tell them."""

import datetime as dt
import statistics
from collections import Counter
from collections.abc import Sequence
from decimal import Decimal
from types import MappingProxyType
from typing import Final, final

import attrs

_PRIZES: Final = MappingProxyType({1: 4, 2: 3, 3: 2})
_PAID: Final = 3


@final
@attrs.define(slots=True, frozen=True)
class Finish:
    """Tournament as its summary ends it: start, buy-in, place, money, final table."""

    tournament: str
    started: dt.datetime
    buyin: Decimal
    place: int
    received: Decimal
    final: bool

    def roi(self) -> float:
        """Returns the money received over the buy-in, less the buy-in."""
        return float(self.received / self.buyin) - 1

    def bounties(self) -> float:
        """Returns the bounties received in buy-ins: the money beyond the prize."""
        prize = self.buyin * _PRIZES.get(self.place, 0)
        return float((self.received - prize) / self.buyin)


@final
@attrs.define(slots=True, frozen=True)
class Totals:
    """Totals of tournaments: counts, places, return with its error, bounties."""

    tournaments: int
    final_tables: int
    places: tuple[tuple[int, int], ...]
    paid: int
    roi: tuple[float, ...]
    bounties: float


@final
@attrs.define(slots=True, frozen=True)
class Ledger:
    """Tournaments that have a summary, summed up."""

    _finishes: Sequence[Finish]

    def totals(self) -> Totals:
        """Returns the counts, the places, the mean return with its error, bounties."""
        places = Counter(finish.place for finish in self._finishes)
        return Totals(
            tournaments=len(self._finishes),
            final_tables=sum(finish.final for finish in self._finishes),
            places=tuple(sorted(places.items())),
            paid=sum(count for place, count in places.items() if place <= _PAID),
            roi=self._roi(),
            bounties=sum(finish.bounties() for finish in self._finishes),
        )

    def _roi(self) -> tuple[float, ...]:
        """Returns the mean return and its standard error, or nothing without one."""
        return spread([finish.roi() for finish in self._finishes])


def spread(numbers: Sequence[float]) -> tuple[float, ...]:
    """Returns the mean of numbers and its standard error, or nothing without any."""
    if not numbers:
        return ()
    if len(numbers) == 1:
        return (numbers[0], 0)
    error = statistics.stdev(numbers) / len(numbers) ** 0.5
    return (statistics.mean(numbers), error)

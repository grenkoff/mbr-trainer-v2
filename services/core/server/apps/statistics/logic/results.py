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
        return 0

    def bounties(self) -> float:
        """Returns the bounties received in buy-ins: the money beyond the prize."""
        return 0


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
class Results:
    """Tournaments that have a summary, summed up."""

    _finishes: Sequence[Finish]

    def totals(self) -> Totals:
        """Returns the counts, the places, the mean return with its error, bounties."""
        return Totals(0, 0, (), 0, (), 0)

"""Interfaces of the charts of push/fold: queue, hands, chip EV model, sums."""

from collections.abc import Sequence
from decimal import Decimal
from typing import Protocol

from server.apps.statistics.logic.charting import Deal, Spot
from server.apps.statistics.logic.decisions import Plan
from server.apps.statistics.logic.leaks import Count, Sift


class Charting(Protocol):
    """Tournaments whose spots wait to be charted, and the spots kept."""

    def stale(self) -> tuple[str, ...]:
        """Returns the first tournament waiting to be charted, if any."""

    def keep(self, tournament: str, spots: tuple[Spot, ...]) -> None:
        """Keeps the spots of a tournament in place of the old ones, no longer waiting."""


class Dealt(Protocol):
    """Hands of the tournaments as the leaks chart them."""

    def dealt(self, tournament: str) -> tuple[Deal, ...]:
        """Returns the hands of a tournament."""


class Chips(Protocol):
    """Model that solves push/fold at a table in chip EV, values in bb."""

    def plans(self, deals: Sequence[Deal]) -> tuple[tuple[Plan, ...], ...]:
        """Returns the solution of every deal, or nothing for one it cannot solve."""


class Charts(Protocol):
    """Spots kept, summed up under the keys asked."""

    def counts(self, sift: Sift, fields: tuple[str, ...]) -> tuple[Count, ...]:
        """Returns the tallies of Hero and of the opponents by the fields given."""

    def worst(self, sift: Sift) -> tuple[Spot, ...]:
        """Returns Hero's costliest spots, the costliest first."""

    def waiting(self) -> int:
        """Returns how many tournaments wait to be charted."""

    def buyins(self) -> tuple[Decimal, ...]:
        """Returns every buy-in charted, the cheapest first."""

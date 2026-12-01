"""Hero's scored decisions as a page of mistakes lists them."""

import math
import operator
from collections.abc import Sequence
from typing import Final, Protocol, final

import attrs

from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.verdicts import Verdicts

ANY: Final = 'any'
_PAGE: Final = 100


class Decisions(Protocol):
    """Hero's push/fold decisions scored against HRC."""

    def scored(self) -> tuple[Scored, ...]:
        """Returns every decision scored."""


@final
@attrs.define(slots=True, frozen=True)
class Query:
    """Which decisions to list: table size, kind, position, every or mistakes, order."""

    players: int = 0
    kind: str = ANY
    position: str = ANY
    every: bool = False
    newest: bool = False
    page: int = 1

    def keeps(self, scored: Scored) -> bool:
        """Tells whether a decision passes the filters of the query."""
        wanted = (
            self.players in {0, scored.players},
            self.kind in {ANY, scored.kind},
            self.position in {ANY, scored.position},
            self.every or scored.loss() > 0,
        )
        return all(wanted)

    def ordered(self, kept: Sequence[Scored]) -> list[Scored]:
        """Returns the decisions the newest or the costliest first."""
        if self.newest:
            return sorted(kept, key=operator.attrgetter('played_at'), reverse=True)
        return sorted(kept, key=operator.methodcaller('loss'), reverse=True)


@final
@attrs.define(slots=True, frozen=True)
class Sheet:
    """One page of decisions, its number, the number of pages and of decisions."""

    rows: tuple[Scored, ...]
    page: int
    pages: int
    total: int
    verdicts: Verdicts


@final
@attrs.define(slots=True, frozen=True)
class Listing:
    """Decisions of a query cut into pages."""

    _kept: Sequence[Scored]
    _verdicts: Verdicts

    def sheet(self, page: int) -> Sheet:
        """Returns a page of the decisions, the last one for a page beyond it."""
        pages = max(1, math.ceil(len(self._kept) / _PAGE))
        shown = min(max(page, 1), pages)
        start = (shown - 1) * _PAGE
        rows = tuple(self._kept[start : start + _PAGE])
        total = len(self._kept)
        return Sheet(rows, shown, pages, total, self._verdicts)

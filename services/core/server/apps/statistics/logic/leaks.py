"""Hero's push/fold summed up by situation, next to the opponents and chip EV."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.charting import Spot


@final
@attrs.define(slots=True, frozen=True)
class Tally:
    """Push/fold decisions: answers, the share the equilibrium plays, the loss in bb."""

    decisions: int = 0
    plays: int = 0
    share: float = 0
    others: int = 0
    judged: int = 0
    mistakes: int = 0
    tight: float = 0
    loose: float = 0

    def __add__(self, other: Tally) -> Tally:
        """Returns the sums of both tallies."""
        return self

    def played(self) -> float:
        """Returns the share of the decisions played."""
        return 0

    def equilibrium(self) -> float:
        """Returns the share of the same spots the chip EV equilibrium plays."""
        return 0

    def loss(self) -> float:
        """Returns the chip EV lost in bb, too tight and too loose."""
        return 0

    def each(self) -> float:
        """Returns the chip EV lost per decision with the cards known, in bb."""
        return 0


@final
@attrs.define(slots=True, frozen=True)
class Count:
    """Tally of the decisions of Hero or of the opponents under one key."""

    hero: bool
    key: tuple[str, ...]
    tally: Tally


@final
@attrs.define(slots=True, frozen=True)
class Row:
    """Situation or group: Hero's tally, the opponents', Hero's costliest hands."""

    key: tuple[str, ...]
    mine: Tally
    theirs: Tally
    worst: tuple[Spot, ...] = ()


@final
@attrs.define(slots=True, frozen=True)
class Leaks:
    """Counts of Hero and the opponents, paired by key."""

    _counts: Sequence[Count]

    def rows(self) -> tuple[Row, ...]:
        """Returns the keys Hero met, the costliest for Hero first."""
        return ()


@final
@attrs.define(slots=True, frozen=True)
class Worst:
    """Hero's costliest hands, to be shown under their situations."""

    _spots: Sequence[Spot]

    def attached(self, rows: Sequence[Row]) -> tuple[Row, ...]:
        """Returns the rows of situations with Hero's costliest hands of each."""
        return tuple(rows)

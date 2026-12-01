"""Hero's decisions against HRC summed up in total, by position and by stack."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.decisions import Scored

type Grouped = tuple[tuple[str, Tally], ...]


@final
@attrs.define(slots=True, frozen=True)
class Tally:
    """Decisions, mistakes, loss in BI, and how many Hero and HRC play."""

    decisions: int = 0
    mistakes: int = 0
    loss: float = 0
    plays: int = 0
    best_plays: int = 0


@final
@attrs.define(slots=True, frozen=True)
class Verdicts:
    """Hero's decisions judged against HRC, to be summed up."""

    _scored: Sequence[Scored]

    def total(self) -> Tally:
        """Returns the sums of every decision."""
        return Tally()

    def positions(self) -> Grouped:
        """Returns the sums by Hero's position, in preflop order."""
        return ()

    def stacks(self) -> Grouped:
        """Returns the sums by the bucket of Hero's stack, the shortest first."""
        return ()

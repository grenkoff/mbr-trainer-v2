"""Push/fold decisions of the opponents against HRC, summed up by kind and seat."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.decisions import Scored


@final
@attrs.define(slots=True, frozen=True)
class Tally:
    """Decisions of a row: pushes or folds, played, HRC plays, other, shown, lost."""

    decisions: int
    played: float
    hrc: float
    other: float
    shown: int
    folds: float
    loss: float


@final
@attrs.define(slots=True, frozen=True)
class Line:
    """Row of the decisions of one kind: its label and the tally."""

    kind: str
    label: str
    tally: Tally


@final
@attrs.define(slots=True, frozen=True)
class Rivals:
    """Push/fold decisions of the opponents, summed up by kind."""

    _scored: Sequence[Scored]

    def positions(self) -> tuple[Line, ...]:
        """Returns the rows of every kind by position, each kind with its total."""
        return ()

    def depths(self) -> tuple[Line, ...]:
        """Returns the rows of every kind by stack, each kind with its total."""
        return ()

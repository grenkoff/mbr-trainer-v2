"""Hero's decisions scored against HRC, for the tests of the statistics."""

import datetime as dt
from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import Choice, Scored

START: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_HALF: Final = tuple(0.5 for _ in range(169))
_GAINS: Final = tuple(3.5 for _ in range(169))


def choice(fold: float) -> Choice:
    """Returns a solution that plays half of every class, each worth 3.5."""
    return Choice((0,), _HALF, _GAINS, fold)


SCORED: Final = Scored(
    hand='BR0',
    played_at=START,
    players=3,
    position='CO',
    kind='open',
    depth=10,
    answer='fold',
    cards=('Ah', 'Kh'),
    choice=choice(3.4),
)


@final
@attrs.define(slots=True, frozen=True)
class Kept:
    """Decisions scored before."""

    decisions: tuple[Scored, ...]

    def scored(self) -> tuple[Scored, ...]:
        """Returns the decisions."""
        return self.decisions

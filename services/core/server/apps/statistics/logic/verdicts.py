"""Hero's decisions against HRC summed up in total, by position and by stack."""

from collections.abc import Callable, Sequence
from operator import attrgetter
from typing import final

import attrs

from server.apps.statistics.logic.decisions import PLAY, Scored
from server.apps.statistics.logic.stages import BUCKETS, POSITIONS, bucket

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

    def __add__(self, other: Tally) -> Tally:
        """Returns the sums of both tallies."""
        return Tally(
            self.decisions + other.decisions,
            self.mistakes + other.mistakes,
            self.loss + other.loss,
            self.plays + other.plays,
            self.best_plays + other.best_plays,
        )


@final
@attrs.define(slots=True, frozen=True)
class Verdicts:
    """Hero's decisions judged against HRC, to be summed up."""

    _scored: Sequence[Scored]

    def total(self) -> Tally:
        """Returns the sums of every decision."""
        return sum(map(self._one, self._scored), Tally())

    def positions(self) -> Grouped:
        """Returns the sums by Hero's position, in preflop order."""
        return self._grouped(POSITIONS, attrgetter('position'))

    def stacks(self) -> Grouped:
        """Returns the sums by the bucket of Hero's stack, the shortest first."""
        return self._grouped(BUCKETS, lambda scored: bucket(scored.depth))

    def _grouped(self, labels: Sequence[str], key: Callable[[Scored], str]) -> Grouped:
        """Returns the sums of each label that has decisions, in the order given."""
        tallies = ((label, self._of(label, key)) for label in labels)
        return tuple((label, tally) for label, tally in tallies if tally.decisions)

    def _of(self, label: str, key: Callable[[Scored], str]) -> Tally:
        """Returns the sums of the decisions of a label."""
        kept = [scored for scored in self._scored if key(scored) == label]
        return Verdicts(kept).total()

    def _one(self, scored: Scored) -> Tally:
        """Returns the tally of one decision."""
        loss = scored.loss()
        return Tally(
            decisions=1,
            mistakes=int(loss > 0),
            loss=loss,
            plays=int(scored.answer == PLAY),
            best_plays=int(scored.best() == PLAY),
        )

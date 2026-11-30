"""Hands the opponents showed after calling a shove or open-shoving, on the grid."""

from collections import Counter
from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.classes import CLASSES, Holding
from server.apps.statistics.logic.mistakes import ANY
from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.stages import BUCKETS, bucket


@final
@attrs.define(slots=True, frozen=True)
class Sight:
    """Shown hands to count: of the final table or the Rush, of a kind, of a stack."""

    final: bool
    kind: str
    depth: str = ANY

    def keeps(self, depth: float) -> bool:
        """Tells whether a stack in bb is the one of the sight, or any is."""
        return self.depth in {ANY, bucket(depth)}


@final
@attrs.define(slots=True, frozen=True)
class Showing:
    """Hands of the opponents, counted by the class they showed."""

    _seen: Sequence[Seen]

    def counts(self, sight: Sight) -> tuple[int, ...]:
        """Returns how many times each of the 169 classes was shown in a sight."""
        kept = (one for one in self._shown(sight) if sight.keeps(one.depth))
        shown = Counter(Holding(one.cards).index() for one in kept)
        return tuple(shown[index] for index in CLASSES)

    def depths(self, sight: Sight) -> tuple[str, ...]:
        """Returns the stacks with hands shown at the stage and of the kind seen."""
        shown = {bucket(one.depth) for one in self._shown(sight)}
        return tuple(label for label in BUCKETS if label in shown)

    def _shown(self, sight: Sight) -> list[Seen]:
        """Returns the hands shown at the stage and of the kind of a sight."""
        return [
            one
            for one in self._seen
            if one.final is sight.final and sight.kind in one.showed()
        ]

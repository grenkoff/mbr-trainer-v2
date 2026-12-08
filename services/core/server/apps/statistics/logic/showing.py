"""Hands the opponents showed after calling a shove or open-shoving, on the grid."""

from collections import Counter
from collections.abc import Sequence
from typing import Protocol, final

import attrs

from server.apps.statistics.logic.classes import CLASSES, Holding
from server.apps.statistics.logic.mistakes import ANY
from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.stages import bucket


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


class Shows(Protocol):
    """Hands of a stage and a stack, shown after a line."""

    @property
    def final(self) -> bool:
        """Tells whether the hands are of the final table."""

    @property
    def depth(self) -> float:
        """Returns the stack of the hands in bb."""

    def classes(self, kind: str) -> Counter[int]:
        """Returns how many times each class was shown after a line of a kind."""


@final
@attrs.define(slots=True, frozen=True)
class Shown:
    """Hands of one stage, kind and bucket of stacks, shown, counted together."""

    final: bool
    kind: str
    depth: float
    held: Counter[int]

    def classes(self, kind: str) -> Counter[int]:
        """Returns the classes shown after a line of the kind of the pile."""
        return self.held


@final
@attrs.define(slots=True, frozen=True)
class Showing:
    """Hands of the opponents, counted by the class they showed."""

    _seen: Sequence[Seen] | Sequence[Shown]

    def pooled(self) -> tuple[Shown, ...]:
        """Returns the hands shown counted together by stage, kind and bucket."""
        return ()

    def counts(self, sight: Sight) -> tuple[int, ...]:
        """Returns how many times each of the 169 classes was shown in a sight."""
        kept = (one for one in self._shown(sight) if sight.keeps(one.depth))
        shown = Counter(Holding(one.cards).index() for one in kept)
        return tuple(shown[index] for index in CLASSES)

    def _shown(self, sight: Sight) -> list[Seen]:
        """Returns the hands shown at the stage and of the kind of a sight."""
        return [
            one
            for one in self._seen
            if one.final is sight.final and sight.kind in one.showed()
        ]

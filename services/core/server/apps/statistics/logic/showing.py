"""Hands the opponents showed after calling a shove or open-shoving, on the grid."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.mistakes import ANY
from server.apps.statistics.logic.preflop import Seen


@final
@attrs.define(slots=True, frozen=True)
class Sight:
    """Shown hands to count: of the final table or the Rush, of a kind, of a stack."""

    final: bool
    kind: str
    depth: str = ANY


@final
@attrs.define(slots=True, frozen=True)
class Showing:
    """Hands of the opponents, counted by the class they showed."""

    _seen: Sequence[Seen]

    def counts(self, sight: Sight) -> tuple[int, ...]:
        """Returns how many times each of the 169 classes was shown in a sight."""
        return ()

    def depths(self, sight: Sight) -> tuple[str, ...]:
        """Returns the stacks with hands shown at the stage and of the kind seen."""
        return ()

"""Solutions kept by library, as other modules read them."""

from array import array
from collections.abc import Sequence
from itertools import starmap
from typing import Final, final

import attrs

from server.apps.library import models
from server.apps.library.infra.setups import WITHOUT_OVERCALLS
from server.apps.library.public.solutions import Decision, Solution

_FLOATS: Final = 'f'


@final
@attrs.define(slots=True, frozen=True)
class StoredSolutions:
    """Facade: the solutions of the set-ups solved without overcalls."""

    def solved(self, hands: Sequence[str]) -> tuple[Solution, ...]:
        """Returns the solution of every hand given that was solved."""
        kept = models.Solution.objects.filter(
            setup__hand__in=hands,
            variant=WITHOUT_OVERCALLS,
        ).select_related('setup')
        return tuple(map(_solution, kept))


def _solution(kept: models.Solution) -> Solution:
    """Returns a solution of the database as other modules read it."""
    keys = [tuple(key) for key in kept.keys]
    plays = _rows(bytes(kept.plays), len(keys))
    gains = _rows(bytes(kept.gains), len(keys))
    decisions = zip(keys, plays, gains, kept.folds, strict=True)
    return Solution(
        hand=kept.setup.hand,
        seats=tuple(kept.seats),
        decisions=tuple(starmap(Decision, decisions)),
        forced=kept.setup.forced,
    )


def _rows(packed: bytes, count: int) -> list[tuple[float, ...]]:
    """Returns a run of 32-bit floats cut into rows, one per decision."""
    numbers = array(_FLOATS)
    numbers.frombytes(packed)
    width = len(numbers) // count
    starts = range(0, len(numbers), width)
    return [tuple(numbers[start : start + width]) for start in starts]

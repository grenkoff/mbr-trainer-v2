"""Hero's preflop counts summed by stage, position and stack."""

import math
from collections import Counter
from collections.abc import Callable, Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.preflop import Seen

type Row = tuple[str, Counter[str]]

_POSITIONS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO', 'BTN', 'SB', 'BB')
_BUCKETS: Final = ((0, 5), (5, 8), (8, 12), (12, 15), (15, 20), (20, 30), (30, math.inf))
_STAGES: Final = (('Rush', False), ('Финальный стол', True))


@final
@attrs.define(slots=True, frozen=True)
class Stage:
    """Preflop counts of one stage: in all, by position and by stack."""

    name: str
    total: Counter[str]
    positions: tuple[Row, ...]
    stacks: tuple[Row, ...]


@final
@attrs.define(slots=True, frozen=True)
class Preflop:
    """Hands Hero sat in, counted by stage."""

    _seen: Sequence[Seen]

    def stages(self) -> tuple[Stage, ...]:
        """Returns the stages Hero played, the Rush first."""
        return ()

"""Hero's preflop counts summed by stage, position and stack."""

import math
import operator
from collections import Counter
from collections.abc import Callable, Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.preflop import Seen

type Row = tuple[str, Counter[str]]

POSITIONS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO', 'BTN', 'SB', 'BB')
_BUCKETS: Final = (
    (0, 5),
    (5, 8),
    (8, 12),
    (12, 15),
    (15, 20),
    (20, 30),
    (30, math.inf),
)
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
        staged = ((name, self._of(final=final)) for name, final in _STAGES)
        return tuple(self._stage(name, seen) for name, seen in staged if seen)

    def _of(self, *, final: bool) -> list[Seen]:
        """Returns the hands of the final table, or of the Rush."""
        return [seen for seen in self._seen if seen.final is final]

    def _stage(self, name: str, seen: Sequence[Seen]) -> Stage:
        """Returns the counts of the hands of one stage."""
        return Stage(
            name=name,
            total=_summed(seen),
            positions=_rows(seen, POSITIONS, operator.attrgetter('position')),
            stacks=_rows(seen, BUCKETS, lambda one: bucket(one.depth)),
        )


def _rows(
    seen: Sequence[Seen],
    labels: Sequence[str],
    label: Callable[[Seen], str],
) -> tuple[Row, ...]:
    """Returns the counts of every label that has hands, in the order of labels."""
    rows = ((name, _summed(_labelled(seen, label, name))) for name in labels)
    return tuple((name, counts) for name, counts in rows if counts)


def _labelled(
    seen: Sequence[Seen],
    label: Callable[[Seen], str],
    name: str,
) -> list[Seen]:
    """Returns the hands of one label."""
    return [one for one in seen if label(one) == name]


def _summed(seen: Sequence[Seen]) -> Counter[str]:
    """Returns the counts of the hands added up."""
    return sum((one.counts() for one in seen), Counter())


def bucket(depth: float) -> str:
    """Returns the label of the bucket of a stack in bb."""
    inside = ((low, high) for low, high in _BUCKETS if low <= depth < high)
    return _bucket(next(inside))


def _bucket(edges: tuple[float, float]) -> str:
    """Returns the label of a bucket of stacks, such as 8-12bb or 30+bb."""
    low, high = edges
    if high == math.inf:
        return f'{low}+bb'
    return f'{low}-{high}bb'


BUCKETS: Final = tuple(map(_bucket, _BUCKETS))

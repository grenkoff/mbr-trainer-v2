"""Hero's preflop counts summed by stage, position and stack."""

import math
import operator
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.pools import Hands, Pool

type Row = tuple[str, Counter[str]]
type Counted = tuple[Hands, Counter[str]]
type Key = tuple[bool, str, str]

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

    _seen: Sequence[Hands]

    def pooled(self) -> tuple[Pool, ...]:
        """Returns the hands counted together by stage, position and bucket."""
        firsts: dict[Key, Hands] = {}
        counts: defaultdict[Key, Counter[str]] = defaultdict(Counter)
        for one in self._seen:
            key = (one.final, one.position, bucket(one.depth))
            firsts.setdefault(key, one)
            counts[key].update(one.counts())
        return tuple(
            Pool(first.final, first.position, first.depth, +counts[key])
            for key, first in firsts.items()
        )

    def stages(self) -> tuple[Stage, ...]:
        """Returns the stages Hero played, the Rush first."""
        staged = ((name, self._of(final=final)) for name, final in _STAGES)
        return tuple(self._stage(name, seen) for name, seen in staged if seen)

    def _of(self, *, final: bool) -> list[Hands]:
        """Returns the hands of the final table, or of the Rush."""
        return [seen for seen in self._seen if seen.final is final]

    def _stage(self, name: str, seen: Sequence[Hands]) -> Stage:
        """Returns the counts of the hands of one stage, each hand counted once."""
        counted = [(one, one.counts()) for one in seen]
        return Stage(
            name=name,
            total=_summed(counts for _, counts in counted),
            positions=_rows(counted, POSITIONS, operator.attrgetter('position')),
            stacks=_rows(counted, BUCKETS, lambda one: bucket(one.depth)),
        )


def _rows(
    counted: Sequence[Counted],
    labels: Sequence[str],
    label: Callable[[Hands], str],
) -> tuple[Row, ...]:
    """Returns the counts of every label that has hands, in the order of labels."""
    totals = _totals(counted, labels, label)
    rows = ((name, +summed) for name, summed in totals.items())
    return tuple((name, summed) for name, summed in rows if summed)


def _totals(
    counted: Sequence[Counted],
    labels: Sequence[str],
    label: Callable[[Hands], str],
) -> dict[str, Counter[str]]:
    """Returns the counts of the hands added up by label, for every label given."""
    totals: dict[str, Counter[str]] = {name: Counter() for name in labels}
    for one, tally in counted:
        totals.get(label(one), Counter()).update(tally)
    return totals


def _summed(counted: Iterable[Counter[str]]) -> Counter[str]:
    """Returns the counts of the hands added up, the zeros left out."""
    total: Counter[str] = Counter()
    for counts in counted:
        total.update(counts)
    return +total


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

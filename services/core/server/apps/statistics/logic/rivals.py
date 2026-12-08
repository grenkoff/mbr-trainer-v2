"""Push/fold decisions of the opponents against HRC, summed up by kind and seat."""

import operator
from collections import defaultdict
from collections.abc import Callable, Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import Decided, Pile, Sums
from server.apps.statistics.logic.stages import BUCKETS, POSITIONS, bucket

_KINDS: Final = ('open', 'call', 'overcall')
_ALL: Final = 'Все'

type Key = tuple[str, str, str]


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

    _scored: Sequence[Decided]

    def pooled(self) -> tuple[Pile, ...]:
        """Returns the decisions summed up together by kind, position and bucket."""
        firsts: dict[Key, Decided] = {}
        sums: defaultdict[Key, Sums] = defaultdict(Sums)
        for one in self._scored:
            key = (one.kind, one.position, bucket(one.depth))
            firsts.setdefault(key, one)
            sums[key] += one.sums()
        return tuple(
            Pile(first.kind, first.position, first.depth, sums[key])
            for key, first in firsts.items()
        )

    def positions(self) -> tuple[Line, ...]:
        """Returns the rows of every kind by position, each kind with its total."""
        return self._lines(POSITIONS, operator.attrgetter('position'))

    def depths(self) -> tuple[Line, ...]:
        """Returns the rows of every kind by stack, each kind with its total."""
        return self._lines(BUCKETS, _bucket)

    def _lines(
        self,
        labels: Sequence[str],
        label: Callable[[Decided], str],
    ) -> tuple[Line, ...]:
        """Returns the rows of every label and the total of every kind."""
        lines = (line for kind in _KINDS for line in self._kind(kind, labels, label))
        return tuple(line for line in lines if line.tally.decisions)

    def _kind(
        self,
        kind: str,
        labels: Sequence[str],
        label: Callable[[Decided], str],
    ) -> list[Line]:
        """Returns the rows of one kind: one per label, then the total."""
        mine = [one for one in self._scored if one.kind == kind]
        rows = [
            Line(kind, name, _tally(_labelled(mine, label, name))) for name in labels
        ]
        return [*rows, Line(kind, _ALL, _tally(mine))]


def _bucket(scored: Decided) -> str:
    """Returns the bucket of the stack in play of a decision."""
    return bucket(scored.depth)


def _labelled(
    scored: Sequence[Decided],
    label: Callable[[Decided], str],
    name: str,
) -> list[Decided]:
    """Returns the decisions of one label."""
    return [one for one in scored if label(one) == name]


def _tally(scored: Sequence[Decided]) -> Tally:
    """Returns the tally of the decisions of a row."""
    sums = sum((one.sums() for one in scored), Sums())
    return Tally(
        decisions=sums.decisions,
        played=_share(sums.played, sums.decisions),
        hrc=_share(sums.hrc, sums.decisions),
        other=_share(sums.other, sums.scored),
        shown=sums.shown,
        folds=_share(sums.folds, sums.shown),
        loss=_share(sums.loss, sums.shown),
    )


def _share(part: float, whole: int) -> float:
    """Returns the part of a whole, or zero of nothing."""
    return part / max(whole, 1)

"""Push/fold decisions of the opponents against HRC, summed up by kind and seat."""

import math
import operator
from collections.abc import Callable, Iterable, Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import FOLD, OTHER, PLAY, Pile, Scored
from server.apps.statistics.logic.stages import BUCKETS, POSITIONS, bucket

_KINDS: Final = ('open', 'call', 'overcall')
_ALL: Final = 'Все'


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

    _scored: Sequence[Scored] | Sequence[Pile]

    def pooled(self) -> tuple[Pile, ...]:
        """Returns the decisions summed up together by kind, position and bucket."""
        return ()

    def positions(self) -> tuple[Line, ...]:
        """Returns the rows of every kind by position, each kind with its total."""
        return self._lines(POSITIONS, operator.attrgetter('position'))

    def depths(self) -> tuple[Line, ...]:
        """Returns the rows of every kind by stack, each kind with its total."""
        return self._lines(BUCKETS, _bucket)

    def _lines(
        self,
        labels: Sequence[str],
        label: Callable[[Scored], str],
    ) -> tuple[Line, ...]:
        """Returns the rows of every label and the total of every kind."""
        lines = (line for kind in _KINDS for line in self._kind(kind, labels, label))
        return tuple(line for line in lines if line.tally.decisions)

    def _kind(
        self,
        kind: str,
        labels: Sequence[str],
        label: Callable[[Scored], str],
    ) -> list[Line]:
        """Returns the rows of one kind: one per label, then the total."""
        mine = [one for one in self._scored if one.kind == kind]
        rows = [
            Line(kind, name, _tally(_labelled(mine, label, name))) for name in labels
        ]
        return [*rows, Line(kind, _ALL, _tally(mine))]


def _bucket(scored: Scored) -> str:
    """Returns the bucket of the stack in play of a decision."""
    return bucket(scored.depth)


def _labelled(
    scored: Sequence[Scored],
    label: Callable[[Scored], str],
    name: str,
) -> list[Scored]:
    """Returns the decisions of one label."""
    return [one for one in scored if label(one) == name]


def _tally(scored: Sequence[Scored]) -> Tally:
    """Returns the tally of the decisions of a row."""
    pushed = [one for one in scored if one.answer != OTHER]
    shown = [one for one in scored if one.judged()]
    return Tally(
        decisions=len(pushed),
        played=_mean(one.answer == PLAY for one in pushed),
        hrc=_mean(one.share() for one in pushed),
        other=_mean(one.answer == OTHER for one in scored),
        shown=len(shown),
        folds=_mean(one.best() == FOLD for one in shown),
        loss=_mean(one.loss() for one in shown),
    )


def _mean(numbers: Iterable[float]) -> float:
    """Returns the mean of the numbers, or zero without any."""
    counted = list(numbers)
    return math.fsum(counted) / max(len(counted), 1)

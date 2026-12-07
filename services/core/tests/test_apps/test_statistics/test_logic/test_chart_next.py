"""Tests of the worker that charts the push/fold of one tournament at a time."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.charting import Deal, Spot
from server.apps.statistics.logic.decisions import Plan
from server.apps.statistics.logic.usecases.chart_next import ChartNext
from tests.test_apps.test_statistics.charted import CALLED, PLAN, deal


@final
@attrs.define(slots=True, frozen=True)
class Queue:
    """Tournaments waiting, and the spots kept of each, in memory."""

    waiting: tuple[str, ...]
    kept: list[tuple[str, tuple[Spot, ...]]] = attrs.field(factory=list)

    def stale(self) -> tuple[str, ...]:
        """Returns the tournaments waiting."""
        return self.waiting

    def keep(self, tournament: str, spots: tuple[Spot, ...]) -> None:
        """Remembers the spots of a tournament."""
        self.kept.append((tournament, spots))


@final
@attrs.define(slots=True, frozen=True)
class Hands:
    """Hands of every tournament: the same two."""

    deals: tuple[Deal, ...]

    def dealt(self, tournament: str) -> tuple[Deal, ...]:
        """Returns the hands."""
        return self.deals


@final
@attrs.define(slots=True, frozen=True)
class Chips:
    """Chip EV model that solves every table the same way and counts the tables."""

    asked: list[int] = attrs.field(factory=list)

    def plans(self, deals: Sequence[Deal]) -> tuple[tuple[Plan, ...], ...]:
        """Returns the same plan for every deal."""
        self.asked.append(len(deals))
        return tuple((PLAN,) for _ in deals)


def test_worker_charts_the_short_hands_of_a_tournament_waiting() -> None:
    queue = Queue(('200000001',))
    chips = Chips()
    hands = Hands((deal(*CALLED), deal(*CALLED, big_blind=100)))

    delivered = ChartNext(queue, hands, chips).deliver()

    assert delivered
    assert chips.asked == [1]
    assert [(tournament, len(spots)) for tournament, spots in queue.kept] == [
        ('200000001', 3),
    ]


def test_worker_rests_without_a_tournament_waiting() -> None:
    queue = Queue(())

    assert not ChartNext(queue, Hands(()), Chips()).deliver()
    assert not queue.kept

"""Tests of the worker that charts the push/fold of one tournament at a time."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.charting import Deal, Spot
from server.apps.statistics.logic.decisions import Plan
from server.apps.statistics.logic.usecases.chart_next import ChartNext
from tests.test_apps.test_statistics.charted import CALLED, PLAN, deal

type Kept = list[tuple[str, int]]


@final
@attrs.define(slots=True, frozen=True)
class Queue:
    """Tournaments waiting, and how many spots were kept of each, in memory."""

    waiting: tuple[str, ...]
    kept: Kept = attrs.field(factory=list)

    def stale(self) -> tuple[str, ...]:
        """Returns the tournaments waiting."""
        return self.waiting

    def keep(self, tournament: str, spots: tuple[Spot, ...]) -> None:
        """Remembers how many spots a tournament has."""
        self.kept.append((tournament, len(spots)))


@final
@attrs.define(slots=True, frozen=True)
class Hands:
    """Hands of every tournament: the same ones."""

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


def test_worker_charts_the_short_hands() -> None:
    queue = Queue(('200000001',))
    chips = Chips()
    deep = deal(*CALLED, big_blind=100)
    hands = Hands((deal(*CALLED), deep))

    delivered = ChartNext(queue, hands, chips).deliver()

    assert delivered
    assert chips.asked == [1]
    assert queue.kept == [('200000001', 3)]


def test_worker_rests_without_a_tournament() -> None:
    queue = Queue(())

    assert not ChartNext(queue, Hands(()), Chips()).deliver()
    assert not queue.kept

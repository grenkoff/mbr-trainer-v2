"""Tests of the worker that sums up one tournament at a time."""

from typing import final

import attrs

from server.apps.statistics.logic.scouting import Digest, Waiting
from server.apps.statistics.logic.usecases.digest_next import DigestNext
from tests.test_apps.test_statistics.scouted import DIGEST

type Kept = list[tuple[Waiting, Digest]]


@final
@attrs.define(slots=True, frozen=True)
class Queue:
    """Tournaments waiting, and the sums kept of each, in memory."""

    waiting: tuple[Waiting, ...]
    kept: Kept = attrs.field(factory=list)

    def stale(self) -> tuple[Waiting, ...]:
        """Returns the tournaments waiting."""
        return self.waiting

    def keep(self, waiting: Waiting, digest: Digest) -> None:
        """Remembers the sums of a tournament."""
        self.kept.append((waiting, digest))


@final
@attrs.define(slots=True, frozen=True)
class Summed:
    """Every tournament summed up the same, the tournaments asked remembered."""

    asked: list[str] = attrs.field(factory=list)

    def digest(self, tournament: str) -> Digest:
        """Returns the same sums."""
        self.asked.append(tournament)
        return DIGEST


def test_worker_sums_up_a_tournament_waiting() -> None:
    waiting = Waiting('200000001', 3)
    queue = Queue((waiting,))
    summed = Summed()

    delivered = DigestNext(queue, summed).deliver()

    assert delivered
    assert summed.asked == ['200000001']
    assert queue.kept == [(waiting, DIGEST)]


def test_worker_tells_when_nothing_waits() -> None:
    queue = Queue(())

    assert not DigestNext(queue, Summed()).deliver()
    assert queue.kept == []

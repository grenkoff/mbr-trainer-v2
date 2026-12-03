"""Loops of library that solve the queue, built by the commands that run them."""

from pathlib import Path
from types import MappingProxyType
from typing import final

import attrs
from django.conf import settings

from server.apps.library.infra.engine import (
    HrcEngine,
    OutcomeFiles,
    Overcalling,
    PushFold,
)
from server.apps.library.infra.queue import StoredQueue
from server.apps.library.infra.setups import WITH_OVERCALLS, WITHOUT_OVERCALLS
from server.apps.library.infra.thermometer import CpuPackage
from server.apps.library.logic.cooling import Cooling, Drain, Worker
from server.apps.library.logic.usecases.solve_next import SolveNext
from server.apps.library.logic.variants import Variants


@final
@attrs.define(slots=True, frozen=True)
class Solving:
    """Factory: the loops that solve the queue, the outcome tables read by each."""

    _queue: StoredQueue
    _thermometer: CpuPackage
    _limits: tuple[float, float]

    def worker(self) -> Worker:
        """Returns the loop that solves the queue until it is stopped."""
        return Worker(self._cooling(), self._queue)

    def drain(self) -> Drain:
        """Returns the loop that solves the queue until nothing waits."""
        return Drain(self._cooling(), self._queue)

    def _cooling(self) -> Cooling:
        """Returns the solving of the queue with the outcome tables read now."""
        payouts, bounty = settings.SOLVER_PAYOUTS, settings.SOLVER_BOUNTY
        tables = OutcomeFiles(Path(settings.SOLVER_OUTCOMES)).tables()
        engines = MappingProxyType({
            WITHOUT_OVERCALLS: HrcEngine(payouts, bounty, PushFold()),
            WITH_OVERCALLS: HrcEngine(payouts, bounty, Overcalling(tables)),
        })
        return Cooling(
            SolveNext(self._queue, Variants(engines)),
            self._thermometer,
            self._limits,
            settings.SOLVER_POLL_INTERVAL,
        )

"""Use case that solves the oldest set-up of the queue."""

from __future__ import annotations

from typing import TYPE_CHECKING, final

import attrs

from server.apps.library.logic.queue import UnsolvableSetupError

if TYPE_CHECKING:
    from server.apps.library.logic.queue import Engine, Queue


@final
@attrs.define(slots=True, frozen=True)
class SolveNext:
    """Solves one set-up of the queue at a time."""

    _queue: Queue
    _engine: Engine

    def deliver(self) -> bool:
        """Solves the oldest set-up waiting; tells whether there was one."""
        for claim in self._queue.claim():
            try:
                solved = self._engine.solve(claim)
            except UnsolvableSetupError as error:
                self._queue.fail(claim, str(error))
            else:
                self._queue.finish(claim, solved)
            return True
        return False

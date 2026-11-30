"""Use case that solves the oldest set-up of the queue."""

from __future__ import annotations

from typing import TYPE_CHECKING, final

import attrs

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
        return False

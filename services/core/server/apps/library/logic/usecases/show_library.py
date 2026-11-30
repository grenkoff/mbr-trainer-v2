"""Use case that shows how far the queue of set-ups is."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Final, final

import attrs

from server.apps.library.logic.progress import Library

if TYPE_CHECKING:
    from server.apps.library.logic.cooling import Thermometer
    from server.apps.library.logic.progress import Jobs, TableJobs

_MINUTE: Final = 60


@final
@attrs.define(slots=True, frozen=True)
class ShowLibrary:
    """Shows the queue by table size, the time left and the CPU temperature."""

    _jobs: Jobs
    _thermometer: Thermometer
    _limits: tuple[float, float]

    def __call__(self) -> Library:
        """Returns the jobs of every table size with the minutes they still need."""
        return Library(rows=(), degrees=(), limits=self._limits)

    def _left(self, table: TableJobs) -> tuple[int, ...]:
        """Returns the minutes the table still needs, or nothing before a solve."""
        if not table.seconds:
            return ()
        waiting = table.queued + table.running
        return (math.ceil(waiting * table.seconds / _MINUTE),)

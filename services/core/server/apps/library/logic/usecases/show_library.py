"""Use case that shows how far the queue of set-ups is."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Final, final

import attrs

from server.apps.library.logic.progress import Library, Row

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
        return Library(
            rows=tuple(map(self._row, self._jobs.tables())),
            degrees=self._thermometer.degrees(),
            limits=self._limits,
        )

    def _row(self, table: TableJobs) -> Row:
        """Returns the jobs of the table with the minutes they still need."""
        if not table.seconds:
            return Row(table=table, minutes=())
        waiting = (table.queued + table.running) * table.seconds
        minutes = math.ceil(waiting / _MINUTE)
        return Row(table=table, minutes=(minutes,))

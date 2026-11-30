"""Tests of the use case that shows how far the queue of set-ups is."""

from typing import Final, final

import attrs

from server.apps.library.logic.progress import Row, TableJobs
from server.apps.library.logic.usecases.show_library import ShowLibrary

_EVEN: Final = TableJobs(2, 3, 1, 2, 0, 30)
_OVER: Final = TableJobs(3, 10, 1, 1, 1, 11)
_FRESH: Final = TableJobs(4, 5, 0, 0, 0, 0)
_LIMITS: Final = (80, 75)


@final
@attrs.define(slots=True, frozen=True)
class _Jobs:
    """Jobs counted before."""

    found: tuple[TableJobs, ...]

    def tables(self) -> tuple[TableJobs, ...]:
        """Returns the jobs counted before."""
        return self.found


@final
@attrs.define(slots=True, frozen=True)
class _Sensor:
    """Thermometer that always reads the same."""

    found: tuple[float, ...]

    def degrees(self) -> tuple[float, ...]:
        """Returns the reading."""
        return self.found


def test_minutes_left_follow_mean_solve_time() -> None:
    jobs = _Jobs((_EVEN, _OVER, _FRESH))

    library = ShowLibrary(jobs, _Sensor(()), _LIMITS)()

    assert library.rows == (
        Row(_EVEN, (2,)),
        Row(_OVER, (3,)),
        Row(_FRESH, ()),
    )


def test_temperature_and_limits_are_shown() -> None:
    shown = ShowLibrary(_Jobs(()), _Sensor((71.5,)), _LIMITS)

    library = shown()

    assert library.degrees == (71.5,)
    assert library.limits == _LIMITS

"""Tests of the use case that shows how far the queue of set-ups is."""

from typing import Final, final

import attrs

from server.apps.library.logic.progress import TableJobs
from server.apps.library.logic.usecases.show_library import ShowLibrary

_EVEN: Final = TableJobs(players=2, queued=3, running=1, done=2, failed=0, seconds=30)
_OVER: Final = TableJobs(players=3, queued=10, running=1, done=1, failed=1, seconds=11)
_FRESH: Final = TableJobs(players=4, queued=5, running=0, done=0, failed=0, seconds=0)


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


def test_minutes_left_follow_the_mean_time_of_a_solve() -> None:
    jobs = _Jobs((_EVEN, _OVER, _FRESH))

    library = ShowLibrary(jobs, _Sensor(()), (80, 75))()

    assert library.rows == ((_EVEN, (2,)), (_OVER, (3,)), (_FRESH, ()))


def test_temperature_and_limits_are_shown() -> None:
    library = ShowLibrary(_Jobs(()), _Sensor((71.5,)), (80, 75))()

    assert library.degrees == (71.5,)
    assert library.limits == (80, 75)

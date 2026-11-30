"""Tests of the loop that solves while the CPU is cool enough."""

from typing import Final, final

import attrs

from server.apps.library.logic.cooling import Cooling

_LIMITS: Final = (80, 75)
_WAIT: Final = 'wait'
_SOLVE: Final = 'solve'


@final
@attrs.define(slots=True)
class _Log:
    """What the loop did, in order."""

    steps: list[str] = attrs.Factory(list)


@final
@attrs.define(slots=True)
class _Readings:
    """Thermometer that reads the temperatures given, then a cool one."""

    temperatures: list[float]
    sensor: bool = True

    def degrees(self) -> tuple[float, ...]:
        """Returns the next temperature, or nothing without a sensor."""
        if not self.sensor:
            return ()
        return (self.temperatures.pop(0),) if self.temperatures else (60.0,)


@final
@attrs.define(slots=True)
class _Work:
    """Queue of a number of set-ups to solve."""

    log: _Log
    left: int

    def deliver(self) -> bool:
        """Solves one set-up when one is left."""
        if not self.left:
            return False
        self.left -= 1
        self.log.steps.append(_SOLVE)
        return True


@final
@attrs.define(slots=True)
class _Stop:
    """Stop that comes at the last of a number of waits."""

    log: _Log
    waits: int

    def wait(self, timeout: float) -> bool:
        """Writes down a wait; tells whether the stop came."""
        self.log.steps.append(_WAIT)
        self.waits -= 1
        return self.waits <= 0


def test_hot_cpu_pauses_until_it_is_cool_again() -> None:
    log = _Log()
    readings = _Readings([85, 78, 74])
    cooling = Cooling(_Work(log, 1), readings, _LIMITS, 1)

    cooling.run(_Stop(log, 3))

    assert log.steps == [_WAIT, _WAIT, _SOLVE, _WAIT]


def test_without_a_sensor_the_queue_never_pauses() -> None:
    log = _Log()
    readings = _Readings([99], sensor=False)
    cooling = Cooling(_Work(log, 2), readings, _LIMITS, 1)

    cooling.run(_Stop(log, 1))

    assert log.steps == [_SOLVE, _SOLVE, _WAIT]

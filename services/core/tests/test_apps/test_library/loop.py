"""Doubles of the work, the thermometer and the stop of the solving loop."""

from typing import Final, final

import attrs

WAIT: Final = 'wait'
CHECK: Final = 'check'
SOLVE: Final = 'solve'
REQUEUE: Final = 'requeue'


@final
@attrs.define(slots=True)
class Log:
    """What the loop did, in order."""

    steps: list[str] = attrs.Factory(list)


@final
@attrs.define(slots=True)
class Readings:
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
class Work:
    """Queue of a number of set-ups to solve."""

    log: Log
    left: int

    def deliver(self) -> bool:
        """Solves one set-up when one is left."""
        if not self.left:
            return False
        self.left -= 1
        self.log.steps.append(SOLVE)
        return True

    def empty(self) -> bool:
        """Tells whether nothing is left."""
        return not self.left


@final
@attrs.define(slots=True)
class StopAfter:
    """Stop that comes at the last of a number of waits."""

    log: Log
    waits: int

    def wait(self, timeout: float) -> bool:
        """Writes down a wait, or a check without one; tells whether the stop came."""
        self.log.steps.append(WAIT if timeout else CHECK)
        self.waits -= 1
        return self.waits <= 0


@final
@attrs.define(slots=True, frozen=True)
class Left:
    """Set-ups a stopped worker left, put back into the queue on request."""

    log: Log

    def requeue(self) -> None:
        """Writes down the requeue."""
        self.log.steps.append(REQUEUE)

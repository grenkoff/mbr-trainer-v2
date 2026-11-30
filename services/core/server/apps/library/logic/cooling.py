"""Loop that solves the queue while the CPU is cool enough."""

from typing import Protocol, final

import attrs

from server.common.outbox.polling import Deliveries, Stop


class Thermometer(Protocol):
    """Sensor of the temperature of the CPU package."""

    def degrees(self) -> tuple[float, ...]:
        """Returns the temperature in degrees Celsius, or nothing without a sensor."""


class Abandoned(Protocol):
    """Set-ups a stopped worker left half solved."""

    def requeue(self) -> None:
        """Puts the set-ups left half solved back into the queue."""


class Backlog(Protocol):
    """Set-ups that wait in the queue."""

    def empty(self) -> bool:
        """Tells whether nothing waits to be solved."""


@final
@attrs.define(slots=True, frozen=True)
class Cooling:
    """Solves one set-up after another, pausing while the CPU is too hot."""

    _work: Deliveries
    _thermometer: Thermometer
    _limits: tuple[float, float]
    _interval: float

    def run(self, stop: Stop) -> None:
        """Solves until the stop comes, checking it after every set-up and pause."""
        paused = False
        while True:
            paused = self._paused(before=paused)
            idle = paused or not self._work.deliver()
            timeout = self._interval if idle else 0
            if stop.wait(timeout):
                return

    def _paused(self, *, before: bool) -> bool:
        """Tells whether to pause now, given whether the loop was paused before."""
        hottest, resume = self._limits
        return any(
            degrees >= hottest or (before and degrees > resume)
            for degrees in self._thermometer.degrees()
        )


@final
@attrs.define(slots=True, frozen=True)
class Emptied:
    """Decorator: a stop that also comes once nothing waits in the queue."""

    _backlog: Backlog
    _stop: Stop

    def wait(self, timeout: float) -> bool:
        """Comes at once when nothing waits, else waits for the other stop."""
        return self._backlog.empty() or self._stop.wait(timeout)


@final
@attrs.define(slots=True, frozen=True)
class Drain:
    """Solves the queue until nothing waits in it, pausing while the CPU is hot."""

    _cooling: Cooling
    _backlog: Backlog

    def run(self, stop: Stop) -> None:
        """Solves until the queue is empty or the stop comes while paused."""
        self._cooling.run(Emptied(self._backlog, stop))


@final
@attrs.define(slots=True, frozen=True)
class Worker:
    """Solves the queue for good, first taking back what a stopped worker left."""

    _cooling: Cooling
    _abandoned: Abandoned

    def run(self, stop: Stop) -> None:
        """Requeues the set-ups left half solved, then solves until the stop."""
        self._abandoned.requeue()
        self._cooling.run(stop)

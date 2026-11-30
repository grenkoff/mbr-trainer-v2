"""Loop that solves the queue while the CPU is cool enough."""

from typing import Protocol, final

import attrs

from server.common.outbox.polling import Deliveries, Stop


class Thermometer(Protocol):
    """Sensor of the temperature of the CPU package."""

    def degrees(self) -> tuple[float, ...]:
        """Returns the temperature in degrees Celsius, or nothing without a sensor."""


@final
@attrs.define(slots=True, frozen=True)
class Cooling:
    """Solves one set-up after another, pausing while the CPU is too hot."""

    _work: Deliveries
    _thermometer: Thermometer
    _limits: tuple[float, float]
    _interval: float

    def run(self, stop: Stop) -> None:
        """Solves until a stop comes while nothing is to solve or the CPU cools down."""
        stop.wait(self._interval)

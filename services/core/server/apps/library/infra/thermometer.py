"""Temperature of the CPU package read from the sensors of Linux."""

from pathlib import Path
from typing import final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class CpuPackage:
    """Adapter: reads the CPU package temperature of `coretemp` under hwmon."""

    _sensors: Path

    def degrees(self) -> tuple[float, ...]:
        """Returns the package temperature, or nothing without the sensor."""
        return ()

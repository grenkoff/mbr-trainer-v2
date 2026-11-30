"""Temperature of the CPU package read from the sensors of Linux."""

from pathlib import Path
from typing import Final, final

import attrs

_DRIVER: Final = 'coretemp'
_PACKAGE: Final = 'Package'
_MILLIDEGREES: Final = 1000
_ENCODING: Final = 'utf-8'


@final
@attrs.define(slots=True, frozen=True)
class CpuPackage:
    """Adapter: reads the CPU package temperature of `coretemp` under hwmon."""

    _sensors: Path

    def degrees(self) -> tuple[float, ...]:
        """Returns the package temperature, or nothing without the sensor."""
        labels = sorted(self._sensors.glob('hwmon*/temp*_label'))
        packages = [label for label in labels if self._package(label)]
        return tuple(self._reading(label) for label in packages[:1])

    def _package(self, label: Path) -> bool:
        """Tells whether the label names the package of `coretemp`."""
        driver = label.with_name('name').read_text(encoding=_ENCODING).strip()
        named = label.read_text(encoding=_ENCODING)
        return driver == _DRIVER and named.startswith(_PACKAGE)

    def _reading(self, label: Path) -> float:
        """Returns the temperature next to the label, in degrees."""
        source = label.with_name(label.name.replace('_label', '_input'))
        return int(source.read_text(encoding=_ENCODING)) / _MILLIDEGREES

"""Tests of the temperature of the CPU package read from hwmon."""

from pathlib import Path

from server.apps.library.infra.thermometer import CpuPackage


def _sensor(folder: Path, driver: str, readings: dict[str, int]) -> None:
    """Writes a hwmon folder of a driver with labelled temperatures."""
    folder.mkdir()
    folder.joinpath('name').write_text(f'{driver}\n')
    for number, (label, millidegrees) in enumerate(readings.items(), start=1):
        folder.joinpath(f'temp{number}_label').write_text(f'{label}\n')
        folder.joinpath(f'temp{number}_input').write_text(f'{millidegrees}\n')


def test_package_temperature_of_coretemp_is_read(tmp_path: Path) -> None:
    _sensor(tmp_path / 'hwmon0', 'acpitz', {'Package id 0': 99000})
    _sensor(tmp_path / 'hwmon1', 'coretemp', {'Core 0': 64000, 'Package id 0': 81500})

    assert CpuPackage(tmp_path).degrees() == (81.5,)


def test_without_coretemp_nothing_is_read(tmp_path: Path) -> None:
    _sensor(tmp_path / 'hwmon0', 'BAT1', {})

    assert CpuPackage(tmp_path).degrees() == ()

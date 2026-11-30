"""How far the queue of set-ups is, as the library page shows it."""

from typing import Protocol, final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class TableJobs:
    """Jobs of the queue for tables of one size, with the mean time of a solve."""

    players: int
    queued: int
    running: int
    done: int
    failed: int
    seconds: float


class Jobs(Protocol):
    """Jobs of the queue counted by the size of the table."""

    def tables(self) -> tuple[TableJobs, ...]:
        """Returns the jobs of every table size, smallest first."""


@final
@attrs.define(slots=True, frozen=True)
class Library:
    """Jobs by table size with the minutes left, if known, and the CPU heat."""

    rows: tuple[tuple[TableJobs, tuple[int, ...]], ...]
    degrees: tuple[float, ...]
    limits: tuple[float, float]

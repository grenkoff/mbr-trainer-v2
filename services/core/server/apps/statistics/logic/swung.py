"""Swings of the tournaments as they are kept and wait to be computed."""

from typing import Protocol

from server.apps.statistics.logic.adjusted import Swings


class Swung(Protocol):
    """Swings kept of the tournaments."""

    def kept(self) -> dict[str, Swings]:
        """Returns the swings kept of every tournament, by its number."""


class Waiting(Protocol):
    """Tournaments whose swings wait to be computed, and the swings kept."""

    def stale(self) -> tuple[str, ...]:
        """Returns a tournament whose swings wait to be computed, if any."""

    def keep(self, tournament: str, swings: Swings) -> None:
        """Keeps the swings of a tournament, computed for its hands so far."""

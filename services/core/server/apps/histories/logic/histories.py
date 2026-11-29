"""Interfaces of the hand histories kept by the module."""

from typing import Protocol

from server.apps.histories.logic.batch import Batch, ImportReport
from server.apps.histories.logic.overview import Overview


class Histories(Protocol):
    """Uploads, tournaments and hands kept by histories."""

    def uploaded(self, digest: str) -> bool:
        """Tells whether a file with the SHA-256 digest was uploaded before."""

    def keep(self, batch: Batch) -> ImportReport:
        """Keeps what is new in the batch and reports it."""


class Totals(Protocol):
    """Totals of what histories keep."""

    def overview(self, latest: int) -> Overview:
        """Returns the totals and the latest uploads, at most so many."""

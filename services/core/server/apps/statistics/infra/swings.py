"""Swings of the tournaments kept in the tables of statistics."""

from typing import final

import attrs

from server.apps.statistics.logic.adjusted import Swings
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class StoredSwings:
    """Tournaments whose swings wait to be computed, and the swings kept."""

    def stale(self) -> tuple[str, ...]:
        """Returns the first tournament whose swings wait to be computed, if any."""
        return ()

    def keep(self, tournament: str, swings: Swings) -> None:
        """Keeps the swings of a tournament, no longer waiting."""


@final
@attrs.define(slots=True, frozen=True)
class StaleSwings:
    """Observer: the tournaments of every upload wait for their swings again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the swings of the tournaments of the fact as waiting."""

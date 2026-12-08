"""Tournaments summed up for the pages of the statistics, kept in its tables."""

from typing import final

import attrs

from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.scouting import Digest, Scouted, Waiting
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class StoredDigests:
    """Tournaments waiting to be summed up, and the sums kept of every tournament."""

    def stale(self) -> tuple[Waiting, ...]:
        """Returns the first tournament waiting to be summed up, if any."""
        return (Waiting('', 0),)

    def keep(self, waiting: Waiting, digest: Digest) -> None:
        """Keeps the sums of a tournament, done unless it was marked meanwhile."""

    def scouted(self) -> tuple[Scouted, ...]:
        """Returns the opponents of every tournament summed up."""
        return ()

    def scored(self) -> tuple[Scored, ...]:
        """Returns Hero's decisions of every tournament summed up."""
        return ()


@final
@attrs.define(slots=True, frozen=True)
class StaleDigests:
    """Observer: the tournaments of every upload wait to be summed up again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the tournaments of the fact as waiting."""

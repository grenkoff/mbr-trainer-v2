"""Use case that sums up the next tournament waiting for the pages of statistics."""

from typing import final

import attrs

from server.apps.statistics.logic.scouting import Digested, Digests


@final
@attrs.define(slots=True, frozen=True)
class DigestNext:
    """Sums up one tournament at a time: its opponents and Hero's decisions."""

    _waiting: Digests
    _digested: Digested

    def deliver(self) -> bool:
        """Sums up and keeps a tournament waiting; tells whether one was."""
        for waiting in self._waiting.stale():
            self._waiting.keep(waiting, self._digested.digest(waiting.tournament))
            return True
        return False

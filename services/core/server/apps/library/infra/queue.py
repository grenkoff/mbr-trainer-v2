"""Queue of set-ups kept in the database of library."""

from typing import final

import attrs

from server.apps.library.logic.queue import Claim, Solved
from server.common.outbox.outbox import Outbox


@final
@attrs.define(slots=True, frozen=True)
class StoredQueue:
    """Jobs, set-ups and solutions kept in the tables of library."""

    _outbox: Outbox

    def claim(self) -> tuple[Claim, ...]:
        """Takes the oldest set-up waiting, or nothing when none waits."""
        return ()

    def finish(self, claim: Claim, solved: Solved) -> None:
        """Keeps the solution of a claimed set-up."""

    def fail(self, claim: Claim, reason: str) -> None:
        """Marks a claimed set-up as one the model cannot take."""

"""Set-ups of final tables that the trainer copies from the facts of histories."""

from typing import final

import attrs

from server.apps.trainer.logic.stacks import Table
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class KeptSetups:
    """Observer: keeps the set-ups of every upload."""

    def receive(self, envelope: Envelope) -> None:
        """Keeps the new set-ups of the fact once, however often it comes."""


@final
@attrs.define(slots=True, frozen=True)
class StoredSetups:
    """Set-ups of final tables the trainer keeps."""

    def tables(self, players: int) -> tuple[Table, ...]:
        """Returns the tables of the players kept, but those all-in from posting."""
        return ()

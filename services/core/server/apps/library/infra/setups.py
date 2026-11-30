"""Set-ups that library copies from the facts of histories."""

from typing import final

import attrs

from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class QueuedSetups:
    """Observer: keeps the set-ups of every upload and queues them for solving."""

    def receive(self, envelope: Envelope) -> None:
        """Keeps the new set-ups of the fact once, however often it comes."""

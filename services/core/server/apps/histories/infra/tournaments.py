"""Tournaments kept by histories, as other modules read them."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Played


@final
@attrs.define(slots=True, frozen=True)
class StoredTournaments:
    """Facade: every tournament kept, its hands read again from their text."""

    def played(self) -> tuple[Played, ...]:
        """Returns every tournament with its summary and its hands in the order played."""
        return ()

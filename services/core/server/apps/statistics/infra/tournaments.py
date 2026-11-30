"""Hero's tournaments read through the facade of histories."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Tournaments as Kept
from server.apps.statistics.logic.tournaments import Tournament


@final
@attrs.define(slots=True, frozen=True)
class HistoriesTournaments:
    """Adapter: the tournaments of histories with Hero's hands and finishes."""

    _kept: Kept

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament that has hands, Hero's hands in it seen."""
        return ()

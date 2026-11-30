"""Spots dealt to Hero, kept in the database of the trainer."""

from typing import final

import attrs

from server.apps.trainer.logic.spots import Spot


@final
@attrs.define(slots=True, frozen=True)
class StoredDeals:
    """Spots dealt to Hero, kept as JSON in the table of deals."""

    def keep(self, spot: Spot) -> str:
        """Keeps the spot and returns its id."""
        return ''

    def find(self, deal: str) -> tuple[Spot, ...]:
        """Returns the spot of the id, or nothing."""
        return ()

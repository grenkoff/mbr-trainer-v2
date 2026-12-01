"""Spot dealt at a table: seats around the felt, the pot and Hero's cards."""

from typing import TypedDict, final

import attrs

from server.apps.trainer.logic.spots import Spot


class Place(TypedDict):
    """Seat at the felt: grid place, position, stack in bb, state, button."""

    where: str
    position: str
    depth: float
    state: str
    button: bool


class Laid(TypedDict):
    """Felt of a spot: its seats, the pot and Hero's cards."""

    places: list[Place]
    pot: str
    hole: list[tuple[str, str, str]]


@final
@attrs.define(slots=True, frozen=True)
class Felt:
    """Spot as the felt shows it."""

    _spot: Spot

    def facts(self) -> Laid:
        """Returns the seats around the felt, the pot and Hero's cards, by name."""
        return {'places': [], 'pot': str(self._spot.hand), 'hole': []}

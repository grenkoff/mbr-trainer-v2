"""Spots dealt to Hero and kept until he answers them."""

from typing import Protocol, final

import attrs

from server.apps.trainer.logic.rating import Standing
from server.apps.trainer.logic.spots import Settings, Spot
from server.apps.trainer.logic.verdict import Verdict


class UnknownDealError(Exception):
    """No spot was dealt under the id given."""


@final
@attrs.define(slots=True, frozen=True)
class Kept:
    """Spot dealt to Hero with the settings it was dealt by."""

    spot: Spot
    settings: Settings


class Deals(Protocol):
    """Spots dealt to Hero, by their ids."""

    def keep(self, kept: Kept) -> str:
        """Keeps the spot with its settings and returns its id."""

    def find(self, deal: str) -> tuple[Kept, ...]:
        """Returns the spot of the id with its settings, or nothing."""


@final
@attrs.define(slots=True, frozen=True)
class Dealt:
    """Spot dealt to Hero under its id."""

    deal: str
    spot: Spot


@final
@attrs.define(slots=True, frozen=True)
class Judged:
    """Spot Hero answered, with the verdict and his rating after it."""

    spot: Spot
    verdict: Verdict
    standing: Standing
    change: float

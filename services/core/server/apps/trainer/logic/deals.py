"""Spots dealt to Hero and kept until he answers them."""

from typing import Protocol, final

import attrs

from server.apps.trainer.logic.spots import Spot
from server.apps.trainer.logic.verdict import Verdict


class UnknownDealError(Exception):
    """No spot was dealt under the id given."""


class Deals(Protocol):
    """Spots dealt to Hero, by their ids."""

    def keep(self, spot: Spot) -> str:
        """Keeps the spot and returns its id."""

    def find(self, deal: str) -> tuple[Spot, ...]:
        """Returns the spot of the id, or nothing."""


@final
@attrs.define(slots=True, frozen=True)
class Dealt:
    """Spot dealt to Hero under its id."""

    deal: str
    spot: Spot


@final
@attrs.define(slots=True, frozen=True)
class Judged:
    """Spot Hero answered, with the verdict."""

    spot: Spot
    verdict: Verdict

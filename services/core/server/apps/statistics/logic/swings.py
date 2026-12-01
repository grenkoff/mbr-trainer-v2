"""Hands of a tournament and the swings of Hero in them."""

import itertools
import operator
from typing import final

import attrs

from server.apps.statistics.logic.allin import Deal


@final
@attrs.define(slots=True, frozen=True)
class Dealt:
    """Hand of a tournament, of the Rush or of the final table."""

    deal: Deal
    final: bool


@final
@attrs.define(slots=True, frozen=True)
class Swings:
    """Swings of Rush chips and final-table money, as they went and adjusted."""

    rush: float = 0
    rush_ev: float = 0
    final: float = 0
    final_ev: float = 0
    final_mine: float = 0
    final_others: float = 0
    start: float = 0
    knockouts: float = 0
    luck_mine: float = 0
    luck_others: float = 0
    knockouts_rush: float = 0
    knockouts_rush_ev: float = 0

    def __add__(self, other: Swings) -> Swings:
        """Returns the swings of two tournaments added up."""
        pairs = zip(attrs.astuple(self), attrs.astuple(other), strict=True)
        return Swings(*itertools.starmap(operator.add, pairs))

"""Tournaments of GG hand histories as other modules see them."""

from decimal import Decimal
from typing import final

import msgspec


@final
class Summary(msgspec.Struct, frozen=True):
    """Summary of a tournament: its buy-in in parts, Hero's place and prize."""

    tournament: str
    buyin: Decimal
    prize_part: Decimal
    rake: Decimal
    bounty_part: Decimal
    place: int
    received: Decimal

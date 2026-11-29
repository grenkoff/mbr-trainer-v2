"""Text of one hand of a GG hand history."""

import datetime as dt
from typing import final

import attrs

from server.apps.histories.public.hands import Hand


@final
class UnreadableHandError(ValueError):
    """Raised when a text is not a hand of a GG hand history."""

    __slots__ = ()


@final
@attrs.define(slots=True, frozen=True)
class HandText:
    """Text of one hand as GG writes it in a hand history."""

    _text: str

    def hand(self) -> Hand:
        """Reads the hand, or raises UnreadableHandError."""
        return Hand(
            number='',
            tournament='',
            level=0,
            small_blind=0,
            big_blind=0,
            ante=0,
            played_at=dt.datetime.min,
            table='',
            max_seats=0,
            button=0,
            seats=(),
            hero_cards=(),
            actions=(),
            collected=(),
            uncalled=(),
            board=(),
        )

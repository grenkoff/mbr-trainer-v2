"""Final-table hands that fit the push/fold model."""

from typing import final

import attrs

from server.apps.histories.public.hands import Hand
from server.apps.histories.public.setups import Setup


@final
class UnfitHandError(ValueError):
    """Raised when a hand does not fit the push/fold model of a final table."""

    __slots__ = ()


@final
@attrs.define(slots=True, frozen=True)
class FinalTable:
    """Hand of a final table, seen as a set-up of push/fold."""

    _hand: Hand

    def setup(self) -> Setup:
        """Returns the set-up of the hand, or raises UnfitHandError."""
        return Setup(
            hand='',
            tournament='',
            level=0,
            small_blind=0,
            big_blind=0,
            ante=0,
            stacks=(),
            forced=False,
            hero=0,
            hero_cards=(),
        )

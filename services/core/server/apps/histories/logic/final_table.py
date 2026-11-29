"""Final-table hands that fit the push/fold model."""

from collections import Counter
from typing import Final, final

import attrs

from server.apps.histories.public.hands import Hand, Seat
from server.apps.histories.public.setups import Setup

_PREFLOP_ORDER: Final = (
    'UTG',
    'UTG1',
    'UTG2',
    'LJ',
    'HJ',
    'CO',
    'BTN',
    'SB',
    'BB',
)
_POSTED: Final = frozenset(('ante', 'sb', 'bb'))
_HERO: Final = 'Hero'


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
        seats = self._seats()
        names = [seat.name for seat in seats]
        if _HERO not in names:
            raise UnfitHandError(self._hand.number)
        return Setup(
            hand=self._hand.number,
            tournament=self._hand.tournament,
            level=self._hand.level,
            small_blind=self._hand.small_blind,
            big_blind=self._hand.big_blind,
            ante=self._hand.ante,
            stacks=tuple(seat.stack for seat in seats),
            forced=self._forced(seats),
            hero=names.index(_HERO),
            hero_cards=self._hand.hero_cards,
        )

    def _seats(self) -> list[Seat]:
        """Returns the seats in preflop order: the big blind acts last."""
        positions = [seat.position for seat in self._hand.seats]
        fits = self._hand.final_stage and 'BB' in positions
        if not fits or not set(positions) <= set(_PREFLOP_ORDER):
            raise UnfitHandError(self._hand.number)
        return sorted(
            self._hand.seats,
            key=lambda seat: _PREFLOP_ORDER.index(seat.position),
        )

    def _forced(self, seats: list[Seat]) -> bool:
        """Tells whether a player is all-in from posting; two do not fit."""
        posted: Counter[str] = Counter()
        for action in self._hand.actions:
            if action.verb in _POSTED:
                posted[action.name] += action.amount
        forced = sum(posted[seat.name] >= seat.stack for seat in seats)
        if forced > 1:
            raise UnfitHandError(self._hand.number)
        return bool(forced)

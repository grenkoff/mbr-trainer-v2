"""Spot dealt at a table with the seats around the felt, the pot and the cards."""

from itertools import starmap
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.trainer.logic.spots import POSITIONS, Spot

_SLOTS: Final = (
    'row-start-3 col-start-3',
    'row-start-3 col-start-1',
    'row-start-2 col-start-1',
    'row-start-1 col-start-1',
    'row-start-1 col-start-2',
    'row-start-1 col-start-3',
    'row-start-1 col-start-4',
    'row-start-1 col-start-5',
    'row-start-2 col-start-5',
    'row-start-3 col-start-5',
)
_SUITS: Final = MappingProxyType({
    's': ('♠', 'text-spade'),
    'h': ('♥', 'text-heart'),
    'd': ('♦', 'text-diamond'),
    'c': ('♣', 'text-club'),
})
_BUTTON: Final = 3


@final
@attrs.define(slots=True, frozen=True)
class Felt:
    """Spot as the felt shows it."""

    _spot: Spot

    def facts(self) -> dict[str, object]:
        """Returns the seats around the felt, the pot and Hero's cards, by name."""
        names = POSITIONS[-len(self._spot.table.stacks) :]
        return {
            'places': list(starmap(self._place, enumerate(names))),
            'pot': self._amount(self._pot()),
            'hole': self._hole(),
        }

    def _place(self, index: int, name: str) -> dict[str, object]:
        """Returns a seat with where it sits from Hero clockwise and what it did."""
        table = self._spot.table
        players = len(table.stacks)
        turn = (index - self._spot.seat.index) % players
        ways = len(_SLOTS)
        slot = round(turn * ways / players) % ways
        return {
            'where': _SLOTS[slot],
            'position': name,
            'stack': self._amount(table.stacks[index]),
            'state': self._state(index),
            'cover': '',
            'button': index == max(players - _BUTTON, 0),
        }

    def _state(self, index: int) -> str:
        """Returns what the seat did, Hero aside: all-in, folded or nothing yet."""
        hero = self._spot.seat.index
        if index == hero:
            return 'hero'
        if index in self._spot.shover:
            return 'all-in'
        return 'folded' if index < hero else ''

    def _pot(self) -> int:
        """Returns the chips of the antes, the blinds and the shoves in the middle."""
        table = self._spot.table
        blinds = (table.small_blind, table.big_blind)
        unposted = len(table.stacks) - len(blinds)
        posts = (0,) * unposted + blinds
        return sum(starmap(self._paid, enumerate(posts)))

    def _paid(self, index: int, post: int) -> int:
        """Returns the chips the seat put in, its stack on a shove or else its posts."""
        stack = self._spot.table.stacks[index]
        if index in self._spot.shover:
            return stack
        return min(stack, self._spot.table.ante + post)

    def _amount(self, chips: int) -> dict[str, str]:
        """Returns an amount of chips in big blinds and in chips."""
        depth = chips / self._spot.table.big_blind
        grouped = format(chips, ',')
        return {'bb': f'{depth:.1f} bb', 'chips': grouped.replace(',', ' ')}

    def _hole(self) -> list[tuple[str, str, str]]:
        """Returns Hero's cards as rank, suit symbol and the colour of the suit."""
        return [
            (rank.replace('T', '10'), *_SUITS[suit])
            for rank, suit in map(tuple, self._spot.cards.split())
        ]

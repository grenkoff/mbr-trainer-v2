"""Tests of the results of a tournament adjusted for the all-ins shown."""

from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final, final

import attrs
import pytest

from server.apps.statistics.logic.adjusted import Adjusted
from server.apps.statistics.logic.allin import Deal, Outcome
from server.apps.statistics.logic.swings import Dealt, Swings

_HERO: Final = 'Hero'
_FIRST: Final = 'v1'
_SECOND: Final = 'v2'
_BOARD: Final = ('2c', '7d', '9h', 'Js', '3s')
_ACES: Final = ('Ah', 'Ad')
_KINGS: Final = ('Kh', 'Kd')
_QUEENS: Final = ('Qh', 'Qd')
_JACKS: Final = ('Jh', 'Jd')
_SECOND_WINS: Final = ((1, 0), 1.0)
_FIRST_WINS: Final = ((0, 1), 1.0)
_TENS: Final = ('Th', 'Td')
_PREFLOP: Final = 'PRE'

type Ranked = tuple[tuple[tuple[int, ...], float], ...]


@final
@attrs.define(slots=True, frozen=True)
class _Boards:
    """Run-outs fixed by the first card shown and the cards of the board."""

    _outcomes: Mapping[tuple[str, int], Ranked]

    def outcomes(
        self,
        holes: Sequence[tuple[str, ...]],
        board: Sequence[str],
    ) -> Ranked:
        """Returns the outcomes fixed for these hands and this board."""
        return self._outcomes[holes[0][0], len(board)]


@final
@attrs.define(slots=True, frozen=True)
class _Chips:
    """Money of Hero: his chips in thousands, less a buy-in per player left."""

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the money of Hero after an outcome."""
        return outcome.stacks[name] / 1000 - len(outcome.alive())


_LIKELY: Final = (((0, 1), 0.75), ((1, 0), 0.25))
_EVEN: Final = (((0, 1), 0.5), ((1, 0), 0.5))
_BOARDS: Final = _Boards(
    MappingProxyType({
        ('Qh', 0): _LIKELY,
        ('Qh', 5): (_SECOND_WINS,),
        ('Ah', 0): _LIKELY,
        ('Ah', 5): (_SECOND_WINS,),
        ('Kh', 0): _EVEN,
        ('Kh', 5): (_SECOND_WINS,),
        ('Th', 0): _LIKELY,
        ('Th', 5): (_FIRST_WINS,),
    }),
)


def _allin(
    stacks: Mapping[str, int],
    put: Mapping[str, int],
    shown: Mapping[str, tuple[str, ...]],
) -> Deal:
    """Returns a hand all-in preflop between the players shown."""
    live = tuple(shown)
    return Deal(stacks, put, live, shown, _BOARD, _PREFLOP, MappingProxyType({}))


def test_rush_chips_and_final_money_are_adjusted() -> None:
    rush = _allin(
        {_HERO: 1000, _FIRST: 1000},
        {_HERO: 1000, _FIRST: 1000},
        {_HERO: _QUEENS, _FIRST: _JACKS},
    )
    mine = _allin(
        {_HERO: 2000, _FIRST: 3000, _SECOND: 4000},
        {_HERO: 2000, _FIRST: 2000},
        {_HERO: _ACES, _FIRST: _JACKS},
    )
    others = _allin(
        {_HERO: 1000, _FIRST: 3000, _SECOND: 4000},
        {_FIRST: 3000, _SECOND: 3000},
        {_FIRST: _KINGS, _SECOND: _JACKS},
    )
    hands = (
        Dealt(rush, final=False),
        Dealt(mine, final=True),
        Dealt(others, final=True),
    )

    swings = Adjusted(hands, _BOARDS, _Chips()).swings()

    assert swings == Swings(
        rush=-1000,
        rush_ev=500,
        final=0,
        final_ev=1.75,
        final_mine=1.25,
        final_others=0.5,
        start=-1,
        luck_mine=-2.25,
        luck_others=0.5,
    )


def _seated(players: int) -> Deal:
    """Returns a hand of the final table where nobody bets."""
    names = (_HERO, *(f'p{seat}' for seat in range(1, players)))
    stacks = dict.fromkeys(names, 1000)
    return Deal(stacks, {}, names, {}, _BOARD, _PREFLOP, MappingProxyType({}))


@pytest.mark.parametrize(
    ('bounties', 'paid'),
    [(1.0, (1, 0.75)), (0, (0, 0))],
)
def test_rush_knockouts_are_paid_as_bounties_tell(
    bounties: float,
    paid: tuple[float, float],
) -> None:
    rush = _allin(
        {_HERO: 5000, _FIRST: 1000},
        {_HERO: 1000, _FIRST: 1000},
        {_HERO: _TENS, _FIRST: _JACKS},
    )
    final = Dealt(_seated(8), final=True)
    hands = (Dealt(rush, final=False), final)

    swings = Adjusted(hands, _BOARDS, _Chips(), (bounties,)).swings()

    assert (swings.knockouts_rush, swings.knockouts_rush_ev) == paid


def test_final_table_tells_knockouts_and_luck() -> None:
    hand = _allin(
        {_HERO: 5000, _FIRST: 1000, _SECOND: 4000},
        {_HERO: 1000, _FIRST: 1000},
        {_HERO: _TENS, _FIRST: _JACKS},
    )
    dealt = (Dealt(hand, final=True),)

    swings = Adjusted(dealt, _BOARDS, _Chips()).swings()

    assert (swings.start, swings.knockouts) == (2, 1)
    assert (swings.luck_mine, swings.luck_others) == (0.75, 0)

"""Hands all-in with run-outs fixed and money told by chips, for tests."""

from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.statistics.logic.allin import Deal, Outcome
from server.apps.statistics.logic.swings import Dealt

HERO: Final = 'Hero'
FIRST: Final = 'v1'
SECOND: Final = 'v2'
ACES: Final = ('Ah', 'Ad')
KINGS: Final = ('Kh', 'Kd')
QUEENS: Final = ('Qh', 'Qd')
JACKS: Final = ('Jh', 'Jd')
TENS: Final = ('Th', 'Td')
_NINES: Final = ('9h', '9d')
_EIGHTS: Final = ('8h', '8d')
_SPLIT: Final = (((0, 2, 3, 0), 1.0),)
_BOARD: Final = ('2c', '7d', '9h', 'Js', '3s')
_PREFLOP: Final = 'PRE'
_SECOND_WINS: Final = ((1, 0), 1.0)
_FIRST_WINS: Final = ((0, 1), 1.0)
_LIKELY: Final = (((0, 1), 0.75), ((1, 0), 0.25))
_EVEN: Final = (((0, 1), 0.5), ((1, 0), 0.5))

type Ranked = tuple[tuple[tuple[int, ...], float], ...]


@final
@attrs.define(slots=True, frozen=True)
class Boards:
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
class Chips:
    """Money of Hero: his chips in thousands, less a buy-in per player left."""

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the money of Hero after an outcome."""
        return outcome.stacks[name] / 1000 - len(outcome.alive())


BOARDS: Final = Boards(
    MappingProxyType({
        ('Qh', 0): _LIKELY,
        ('Qh', 5): (_SECOND_WINS,),
        ('Ah', 0): _LIKELY,
        ('Ah', 5): (_SECOND_WINS,),
        ('Kh', 0): _EVEN,
        ('Kh', 5): (_SECOND_WINS,),
        ('Th', 0): _LIKELY,
        ('Th', 5): (_FIRST_WINS,),
        (_NINES[0], 0): _SPLIT,
        (_NINES[0], 5): _SPLIT,
        (_EIGHTS[0], 0): (_FIRST_WINS,),
        (_EIGHTS[0], 5): (_FIRST_WINS,),
    }),
)


def allin(
    stacks: Mapping[str, int],
    put: Mapping[str, int],
    shown: Mapping[str, tuple[str, ...]],
) -> Deal:
    """Returns a hand all-in preflop between the players shown."""
    live = tuple(shown)
    return Deal(stacks, put, live, shown, _BOARD, _PREFLOP, MappingProxyType({}))


def seated(players: int) -> Deal:
    """Returns a hand of the final table where nobody bets."""
    names = (HERO, *(f'p{seat}' for seat in range(1, players)))
    stacks = dict.fromkeys(names, 1000)
    return Deal(stacks, {}, names, {}, _BOARD, _PREFLOP, MappingProxyType({}))


def ending() -> tuple[Dealt, ...]:
    """Returns a Rush hand where Hero busts a player, then a final table of eight."""
    rush = allin(
        {HERO: 5000, FIRST: 1000},
        {HERO: 1000, FIRST: 1000},
        {HERO: TENS, FIRST: JACKS},
    )
    return (Dealt(rush, final=False), Dealt(seated(8), final=True))


def crowded() -> tuple[Dealt, ...]:
    """Returns a Rush hand where Hero busts two players, then a final table of eight."""
    rush = allin(
        {HERO: 5000, 'a': 3000, 'b': 1000, 'c': 2000},
        {HERO: 3000, 'a': 3000, 'b': 1000, 'c': 2000},
        {HERO: _NINES, 'a': KINGS, 'b': QUEENS, 'c': JACKS},
    )
    return (Dealt(rush, final=False), Dealt(seated(8), final=True))


def explained() -> tuple[Dealt, ...]:
    """Returns a Rush knockout of Hero, then one of his at a final table of eight."""
    stacks = dict(seated(8).stacks) | {HERO: 5000}
    put = {HERO: 1000, 'p1': 1000}
    final = allin(stacks, put, {HERO: _EIGHTS, 'p1': JACKS})
    return (ending()[0], Dealt(final, final=True))

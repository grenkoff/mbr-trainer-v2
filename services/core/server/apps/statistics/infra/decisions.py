"""Hero's decisions read through the facades of histories and library."""

from typing import Final, final

import attrs

from server.apps.histories.public.hands import Hand, Seat
from server.apps.histories.public.tournaments import Tournaments
from server.apps.library.public.solutions import Solution, Solutions
from server.apps.statistics.logic.decisions import Choice, Plan, Scored, Table
from server.apps.statistics.logic.preflop import HERO, Move
from server.apps.statistics.logic.scoring import Scoring

_POSITIONS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO', 'BTN', 'SB', 'BB')
_PREFLOP: Final = 'PRE'
_BETTING: Final = frozenset(('fold', 'check', 'call', 'bet', 'raise'))


@final
@attrs.define(slots=True, frozen=True)
class ScoredDecisions:
    """Adapter: Hero's final-table hands scored against the solutions of library."""

    _tournaments: Tournaments
    _solutions: Solutions

    def scored(self) -> tuple[Scored, ...]:
        """Returns Hero's push/fold decisions of every hand solved."""
        hands = [
            hand
            for played in self._tournaments.played()
            for hand in played.hands
            if hand.final_stage and any(seat.name == HERO for seat in hand.seats)
        ]
        numbers = [hand.number for hand in hands]
        plans = {
            solution.hand: solution for solution in self._solutions.solved(numbers)
        }
        return tuple(
            scored
            for hand in hands
            if hand.number in plans
            for scored in Scoring(_table(hand), _plan(plans[hand.number])).scored()
            if scored.judged()
        )


def _table(hand: Hand) -> Table:
    """Returns a final-table hand of histories as the scoring reads it."""
    seats = sorted(hand.seats, key=_order)
    moves = (
        Move(action.name, action.verb, action.all_in)
        for action in hand.actions
        if action.street == _PREFLOP and action.verb in _BETTING
    )
    return Table(
        hand=hand.number,
        played_at=hand.played_at,
        big_blind=hand.big_blind,
        seats=tuple((seat.name, seat.stack) for seat in seats),
        moves=tuple(moves),
        cards=hand.cards,
    )


def _order(seat: Seat) -> int:
    """Returns the place of a seat in preflop order."""
    return _POSITIONS.index(seat.position)


def _plan(solution: Solution) -> Plan:
    """Returns a solution of library as the scoring reads it."""
    choices = (
        Choice(decision.key, decision.plays, decision.gains, decision.fold)
        for decision in solution.decisions
    )
    return Plan(solution.seats, tuple(choices), forced=solution.forced)

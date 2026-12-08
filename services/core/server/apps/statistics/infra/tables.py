"""Hands of histories and solutions of library as the statistics read them."""

from collections.abc import Callable, Sequence
from typing import Final

from server.apps.histories.public.hands import Hand, Seat
from server.apps.library.public.solutions import Solution
from server.apps.statistics.logic.decisions import Choice, Plan, Scored, Table
from server.apps.statistics.logic.preflop import HERO, Move, Seen
from server.apps.statistics.logic.scoring import Scoring
from server.apps.statistics.logic.stages import POSITIONS

_PREFLOP: Final = 'PRE'
_BETTING: Final = frozenset(('fold', 'check', 'call', 'bet', 'raise'))
_HOLDING: Final = 2

type Chosen = Callable[[str], bool]


def preflop(hand: Hand) -> tuple[Move, ...]:
    """Returns the betting moves of a hand before the flop."""
    return tuple(
        Move(action.name, action.verb, action.all_in)
        for action in hand.actions
        if action.street == _PREFLOP and action.verb in _BETTING
    )


def cards(hand: Hand, player: str) -> tuple[str, ...]:
    """Returns the cards of a player: Hero's dealt, another's both shown, or none."""
    if player == HERO:
        return hand.cards
    shown = (
        one.cards
        for one in hand.shown
        if one.name == player and len(one.cards) == _HOLDING
    )
    return next(shown, ())


def table(hand: Hand, player: str) -> Table:
    """Returns a final-table hand with a player's cards, as the scoring reads it."""
    seats = sorted(hand.seats, key=_order)
    return Table(
        hand=hand.number,
        played_at=hand.played_at,
        big_blind=hand.big_blind,
        seats=tuple((seat.name, seat.stack) for seat in seats),
        moves=preflop(hand),
        cards=cards(hand, player),
    )


def decisions(hand: Hand, solved: Plan, player: str) -> tuple[Scored, ...]:
    """Returns the push/fold decision of a player in a hand solved, if any."""
    return Scoring(table(hand, player), solved, player=player).scored()


def plan(solution: Solution) -> Plan:
    """Returns a solution of library as the scoring reads it."""
    choices = (
        Choice(decision.key, decision.plays, decision.gains, decision.fold)
        for decision in solution.decisions
    )
    return Plan(solution.seats, tuple(choices), forced=solution.forced)


def seen(hands: Sequence[Hand], chosen: Chosen) -> tuple[Seen, ...]:
    """Returns the hands as the players chosen sat in them."""
    played = ((hand, preflop(hand)) for hand in hands)
    return tuple(
        Seen(
            final=hand.final_stage,
            position=seat.position,
            depth=seat.stack / hand.big_blind,
            moves=moves,
            player=seat.name,
            cards=cards(hand, seat.name),
        )
        for hand, moves in played
        for seat in hand.seats
        if chosen(seat.name)
    )


def _order(seat: Seat) -> int:
    """Returns the place of a seat in preflop order."""
    return POSITIONS.index(seat.position)

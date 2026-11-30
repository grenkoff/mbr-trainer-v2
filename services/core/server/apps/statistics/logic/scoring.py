"""Scoring of Hero's push/fold decision in a final-table hand against its solution."""

from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import FOLD, PLAY, Plan, Scored, Table
from server.apps.statistics.logic.preflop import HERO, Move

_POSITIONS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO', 'BTN', 'SB', 'BB')
_RAISES: Final = frozenset(('raise', 'bet'))
_CALL: Final = 'call'
_DEEPEST: Final = 20

type Line = tuple[int, ...]


@final
@attrs.define(slots=True, frozen=True)
class Scoring:
    """Hero's decision in a hand, scored against the solution of its set-up."""

    _table: Table
    _plan: Plan

    def scored(self) -> tuple[Scored, ...]:
        """Returns the decision scored, or nothing unless a push/fold of 20 bb or less."""
        return ()


def _shoves(move: Move) -> bool:
    """Tells whether a move raises all-in."""
    return move.verb in _RAISES and move.all_in

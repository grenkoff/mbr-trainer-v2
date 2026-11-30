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
    _player: str = HERO

    def scored(self) -> tuple[Scored, ...]:
        """Returns the decision, or nothing unless a push/fold of 20 bb or less."""
        if self._plan.forced or not self._table.cards:
            return ()
        return tuple(
            self._score(line, answer)
            for line in self._line()
            for answer in self._answer(line)
            if self._depth(line) <= _DEEPEST
        )

    def _line(self) -> tuple[Line, ...]:
        """Returns the shover before Hero, nothing for an open, or no line at all."""
        before = self._before()
        if not before:
            return ((),)
        if len(before) == 1 and _shoves(before[0]):
            return ((_seat(self._table, before[0].name),),)
        return ()

    def _before(self) -> list[Move]:
        """Returns the moves before Hero's first one that put chips in."""
        moves = self._table.moves
        heroes = [index for index, move in enumerate(moves) if move.name == HERO]
        cut = heroes[0] if heroes else len(moves)
        return [move for move in moves[:cut] if move.verb != FOLD]

    def _answer(self, line: Line) -> tuple[str, ...]:
        """Returns Hero's answer, play or fold, or nothing for a limp or small raise."""
        moves = self._table.moves
        mine = [move for move in moves if move.name == HERO][:1]
        folds = [FOLD for move in mine if move.verb == FOLD]
        plays = [
            PLAY for move in mine if _shoves(move) or (move.verb == _CALL and line)
        ]
        return (*folds, *plays)

    def _depth(self, line: Line) -> float:
        """Returns the stacks in play in bb: Hero's against the shover or deepest."""
        seats = self._table.seats
        hero = _seat(self._table, HERO)
        rivals = seats[hero + 1 :]
        if line:
            rivals = (seats[line[0]],)
        deepest = max(stack for _, stack in rivals)
        return min(seats[hero][1], deepest) / self._table.big_blind

    def _score(self, line: Line, answer: str) -> Scored:
        """Returns Hero's decision with the choice of the solver after its line."""
        hero = _seat(self._table, HERO)
        key = tuple(map(self._plan.seats.index, (*line, hero)))
        choice = next(choice for choice in self._plan.choices if choice.key == key)
        return Scored(
            hand=self._table.hand,
            played_at=self._table.played_at,
            players=len(self._table.seats),
            position=_POSITIONS[-len(self._table.seats) :][hero],
            kind='call' if line else 'open',
            depth=self._depth(line),
            answer=answer,
            cards=self._table.cards,
            choice=choice,
        )


def _seat(table: Table, name: str) -> int:
    """Returns the preflop seat of a player at a table."""
    return [seated for seated, _ in table.seats].index(name)


def _shoves(move: Move) -> bool:
    """Tells whether a move raises all-in."""
    return move.verb in _RAISES and move.all_in

"""Scoring of a push/fold decision in a final-table hand against its solution."""

import itertools
from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import (
    FOLD,
    OTHER,
    PLAY,
    Choice,
    Plan,
    Scored,
    Table,
)
from server.apps.statistics.logic.preflop import HERO, Move
from server.apps.statistics.logic.stages import POSITIONS

_RAISES: Final = frozenset(('raise', 'bet'))
_CALL: Final = 'call'
_DEEPEST: Final = 20
_FOLLOWS: Final = ((), (_CALL,))
_KINDS: Final = ('open', 'call', 'overcall')

type Line = tuple[int, ...]


@final
@attrs.define(slots=True, frozen=True)
class Scoring:
    """Decision of a player in a hand, scored against the solution of its set-up."""

    _table: Table
    _plan: Plan
    _player: str = HERO

    def scored(self) -> tuple[Scored, ...]:
        """Returns the decision, or nothing unless a push/fold of 20 bb or less."""
        if self._plan.forced:
            return ()
        return tuple(
            self._score(line, answer)
            for line in self._line()
            if self._choices(line)
            for answer in self._answer(line)
            if self._depth(line) <= _DEEPEST
        )

    def _line(self) -> tuple[Line, ...]:
        """Returns the shover and a caller before the player, or nothing to open."""
        before = self._before()
        if not before:
            return ((),)
        shove, *follows = before
        if _shoves(shove) and tuple(move.verb for move in follows) in _FOLLOWS:
            return (tuple(_seat(self._table, move.name) for move in before),)
        return ()

    def _before(self) -> list[Move]:
        """Returns the moves before the player's first one that put chips in."""
        before = itertools.takewhile(
            lambda move: move.name != self._player,
            self._table.moves,
        )
        return [move for move in before if move.verb != FOLD]

    def _answer(self, line: Line) -> tuple[str, ...]:
        """Returns the answer of the player: play, fold or other for a limp or raise."""
        moves = self._table.moves
        mine = [move for move in moves if move.name == self._player][:1]
        return tuple(_told(move, line) for move in mine)

    def _depth(self, line: Line) -> float:
        """Returns the player's stack in bb, capped by the deepest rival in the pot."""
        seats = self._table.seats
        player = _seat(self._table, self._player)
        rivals = seats[player + 1 :]
        if line:
            rivals = tuple(seats[seat] for seat in line)
        deepest = max(stack for _, stack in rivals)
        return min(seats[player][1], deepest) / self._table.big_blind

    def _score(self, line: Line, answer: str) -> Scored:
        """Returns the decision with the choice of the solver after its line."""
        player = _seat(self._table, self._player)
        return Scored(
            hand=self._table.hand,
            played_at=self._table.played_at,
            players=len(self._table.seats),
            position=POSITIONS[-len(self._table.seats) :][player],
            kind=_KINDS[len(line)],
            depth=self._depth(line),
            answer=answer,
            cards=self._table.cards,
            choice=self._choices(line)[0],
        )

    def _choices(self, line: Line) -> tuple[Choice, ...]:
        """Returns the choice of the solver after the line, if it has one."""
        player = _seat(self._table, self._player)
        key = tuple(map(self._plan.seats.index, (*line, player)))
        return tuple(choice for choice in self._plan.choices if choice.key == key)


def _seat(table: Table, name: str) -> int:
    """Returns the preflop seat of a player at a table."""
    return [seated for seated, _ in table.seats].index(name)


def _told(move: Move, line: Line) -> str:
    """Returns the answer of a move after a line: play, fold or other."""
    if move.verb == FOLD:
        return FOLD
    if _shoves(move) or (move.verb == _CALL and line):
        return PLAY
    return OTHER


def _shoves(move: Move) -> bool:
    """Tells whether a move raises all-in."""
    return move.verb in _RAISES and move.all_in

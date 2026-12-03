"""HRC model of the Rust extension module, as library solves with it."""

from pathlib import Path
from typing import TYPE_CHECKING, Final, Protocol, final

import attrs
from solver import HrcTable, OvercallHrcTable, ThreeWay

from server.apps.library.logic.queue import Claim, Solved, UnsolvableSetupError

if TYPE_CHECKING:
    from solver import Decision

_ORDERS: Final = 'equity3.f32'
_TIES: Final = 'equity3_ties.f32'


class Game(Protocol):
    """Way a table of the HRC model is played."""

    def __call__(self, table: HrcTable) -> tuple[list[int], list[Decision]]:
        """Returns the preflop seats in the order of the solver, and the decisions."""


@final
@attrs.define(slots=True, frozen=True)
class PushFold:
    """Adapter: plays a table of the HRC model as push/fold, one call at most."""

    def __call__(self, table: HrcTable) -> tuple[list[int], list[Decision]]:
        """Returns the seats and the decisions without overcalls."""
        return table()


@final
@attrs.define(slots=True, frozen=True)
class Overcalling:
    """Adapter: plays a table of the HRC model with overcalls, now and in the next hands."""

    _tables: ThreeWay

    def __call__(self, table: HrcTable) -> tuple[list[int], list[Decision]]:
        """Returns the seats and the decisions with overcalls."""
        return OvercallHrcTable(table, self._tables)()


@final
@attrs.define(slots=True, frozen=True)
class OutcomeFiles:
    """Adapter: the outcome tables of 3-way all-ins in their files."""

    _folder: Path

    def tables(self) -> ThreeWay:
        """Returns the tables read from the files of the folder."""
        return ThreeWay(
            (self._folder / _ORDERS).read_bytes(),
            (self._folder / _TIES).read_bytes(),
        )


@final
@attrs.define(slots=True, frozen=True)
class HrcEngine:
    """Adapter: solves set-ups with the HRC model of the extension `solver`."""

    _payouts: tuple[float, ...]
    _bounty: float
    _game: Game

    def solve(self, claim: Claim) -> Solved:
        """Returns the solution of the set-up, or raises UnsolvableSetupError."""
        bounty = (self._bounty, True)
        table = HrcTable(claim.stacks, claim.blinds, self._payouts, bounty)
        try:
            seats, decisions = self._game(table)
        except ValueError as error:
            raise UnsolvableSetupError(str(error)) from error
        return self._solved(seats, decisions)

    def _solved(self, seats: list[int], decisions: list[Decision]) -> Solved:
        """Returns the decisions of the extension as a solution."""
        keys, plays, gains, folds = zip(*decisions, strict=True)
        return Solved(
            seats=tuple(seats),
            keys=tuple(map(tuple, keys)),
            plays=tuple(map(tuple, plays)),
            gains=tuple(map(tuple, gains)),
            folds=tuple(folds),
        )

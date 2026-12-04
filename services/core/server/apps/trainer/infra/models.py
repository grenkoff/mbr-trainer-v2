"""Models of the Rust extension module that solve the tables of the trainer."""

from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol, final

import attrs
from solver import (
    FinalTable,
    HrcTable,
    OvercallHrcTable,
    OvercallTable,
    ThreeWay,
)

from server.apps.trainer.logic.solving import Decision, Model, Solved
from server.apps.trainer.logic.stacks import Table

if TYPE_CHECKING:
    from solver import Decision as Answer


class Game(Protocol):
    """Way the players play a table: push/fold, or with overcalls too."""

    def hrc(self, table: HrcTable) -> tuple[list[int], list[Answer]]:
        """Returns the seats in the order of the solver and the decisions."""

    def final(self, table: FinalTable) -> list[Answer]:
        """Returns the decisions of the players in preflop order."""


@final
@attrs.define(slots=True, frozen=True)
class Shoves:
    """Strategy: push/fold, the players behind a call fold."""

    def hrc(self, table: HrcTable) -> tuple[list[int], list[Answer]]:
        """Returns the push/fold solution of the HRC table."""
        return table()

    def final(self, table: FinalTable) -> list[Answer]:
        """Returns the push/fold solution of the table."""
        return table()


@final
@attrs.define(slots=True, frozen=True)
class Overcalls:
    """Strategy: the players behind a call may overcall."""

    _tables: Callable[[], ThreeWay]

    def hrc(self, table: HrcTable) -> tuple[list[int], list[Answer]]:
        """Returns the solution of the HRC table with overcalls."""
        return OvercallHrcTable(table, self._tables())()

    def final(self, table: FinalTable) -> list[Answer]:
        """Returns the solution of the table with overcalls."""
        return OvercallTable(table, self._tables())()


@final
@attrs.define(slots=True, frozen=True)
class NextHand:
    """Adapter: the HRC model, which values the chips by the next hand."""

    _payouts: tuple[float, ...]
    _bounty: tuple[float, bool]
    _game: Game

    def solve(self, table: Table) -> Solved:
        """Returns the decisions with the preflop seats in the order of the solver."""
        blinds = (table.small_blind, table.big_blind, table.ante)
        hrc = HrcTable(table.stacks, blinds, self._payouts, self._bounty)
        seats, answers = self._game.hrc(hrc)
        return Solved(tuple(seats), tuple(map(_decision, answers)))


@final
@attrs.define(slots=True, frozen=True)
class PushFold:
    """Adapter: push/fold valued by prizes and bounties at the end of the hand."""

    _payouts: tuple[float, ...]
    _bounty: tuple[float, bool]
    _game: Game

    def solve(self, table: Table) -> Solved:
        """Returns the decisions, the players sitting in preflop order."""
        answers = self._game.final(
            FinalTable(
                table.stacks,
                self._posted(table),
                self._payouts,
                self._bounty,
            ),
        )
        seats = tuple(range(len(table.stacks)))
        return Solved(seats, tuple(map(_decision, answers)))

    def _posted(self, table: Table) -> list[int]:
        """Returns what every player posts: the ante, and the blinds last."""
        posted = [table.ante for _ in table.stacks]
        posted[-2] += table.small_blind
        posted[-1] += table.big_blind
        return posted


@final
@attrs.define(slots=True, frozen=True)
class Catalog:
    """Factory: the models of the trainer by their names."""

    _payouts: tuple[float, ...]
    _bounty: float

    def models(self, game: Game) -> Mapping[str, Model]:
        """Returns every model with the prizes and the mean bounty, playing the game."""
        payouts = self._payouts
        return MappingProxyType({
            'hrc': NextHand(payouts, (self._bounty, True), game),
            'bounty': PushFold(payouts, (self._bounty, True), game),
            'bounty-now': PushFold(payouts, (self._bounty, False), game),
            'icm': PushFold(payouts, (0, False), game),
        })


def _decision(answer: Answer) -> Decision:
    """Returns a decision of the extension as the trainer reads it."""
    key, plays, gains, fold = answer
    return Decision(tuple(key), tuple(plays), tuple(gains), fold)

"""Models of the Rust extension module that solve the tables of the trainer."""

from collections.abc import Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, final

import attrs
from solver import FinalTable, HrcTable

from server.apps.trainer.logic.solving import Decision, Model, Solved
from server.apps.trainer.logic.stacks import Table

if TYPE_CHECKING:
    from solver import Decision as Answer


@final
@attrs.define(slots=True, frozen=True)
class NextHand:
    """Adapter: the HRC model, which values the chips by the next hand."""

    _payouts: tuple[float, ...]
    _bounty: tuple[float, bool]

    def solve(self, table: Table) -> Solved:
        """Returns the decisions with the preflop seats in the order of the solver."""
        blinds = (table.small_blind, table.big_blind, table.ante)
        seats, answers = HrcTable(table.stacks, blinds, self._payouts, self._bounty)()
        return Solved(tuple(seats), tuple(map(_decision, answers)))


@final
@attrs.define(slots=True, frozen=True)
class PushFold:
    """Adapter: push/fold valued by prizes and bounties at the end of the hand."""

    _payouts: tuple[float, ...]
    _bounty: tuple[float, bool]

    def solve(self, table: Table) -> Solved:
        """Returns the decisions, the players sitting in preflop order."""
        answers = FinalTable(
            table.stacks,
            self._posted(table),
            self._payouts,
            self._bounty,
        )()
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

    def models(self) -> Mapping[str, Model]:
        """Returns every model with the prizes and the mean bounty."""
        payouts = self._payouts
        return MappingProxyType({
            'hrc': NextHand(payouts, (self._bounty, True)),
            'bounty': PushFold(payouts, (self._bounty, True)),
            'bounty-now': PushFold(payouts, (self._bounty, False)),
            'icm': PushFold(payouts, (0, False)),
        })


def _decision(answer: Answer) -> Decision:
    """Returns a decision of the extension as the trainer reads it."""
    key, plays, gains, fold = answer
    return Decision(tuple(key), tuple(plays), tuple(gains), fold)

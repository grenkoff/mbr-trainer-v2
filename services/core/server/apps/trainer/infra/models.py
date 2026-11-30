"""Models of the Rust extension module that solve the tables of the trainer."""

from typing import final

import attrs

from server.apps.trainer.logic.solving import Solved
from server.apps.trainer.logic.stacks import Table


@final
@attrs.define(slots=True, frozen=True)
class NextHand:
    """Adapter: the HRC model, which values the chips by the next hand."""

    _payouts: tuple[float, ...]
    _bounty: tuple[float, bool]

    def solve(self, table: Table) -> Solved:
        """Returns the decisions with the preflop seats in the order of the solver."""
        return Solved((), ())


@final
@attrs.define(slots=True, frozen=True)
class PushFold:
    """Adapter: push/fold valued by the prizes and the bounties at the end of the hand."""

    _payouts: tuple[float, ...]
    _bounty: tuple[float, bool]

    def solve(self, table: Table) -> Solved:
        """Returns the decisions, the players sitting in preflop order."""
        return Solved((), ())

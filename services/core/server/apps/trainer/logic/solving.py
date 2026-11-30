"""Solutions of push/fold at a table, as the trainer reads them."""

from typing import Protocol, final

import attrs

from server.apps.trainer.logic.stacks import Table


@final
@attrs.define(slots=True, frozen=True)
class Decision:
    """Push or call of one player after a line, with its value per class of hands."""

    key: tuple[int, ...]
    plays: tuple[float, ...]
    gains: tuple[float, ...]
    fold: float


@final
@attrs.define(slots=True, frozen=True)
class Solved:
    """Decisions of a table and the preflop seat of every player of the solver."""

    seats: tuple[int, ...]
    decisions: tuple[Decision, ...]


class Model(Protocol):
    """Model of the value of the chips that solves push/fold at a table."""

    def solve(self, table: Table) -> Solved:
        """Returns the decisions of every player at the table."""

"""Shown hands run out by the Rust extension module."""

from collections.abc import Sequence
from typing import final

import attrs
from solver import Showdown

from server.apps.statistics.logic.allin import Ranked


@final
@attrs.define(slots=True, frozen=True)
class SolverRunouts:
    """Adapter: the showdowns of the extension module as the results read them."""

    def outcomes(
        self,
        holes: Sequence[tuple[str, ...]],
        board: Sequence[str],
    ) -> Ranked:
        """Returns how many players beat each one, with its probability, per outcome."""
        pairs = [(first, second) for first, second in holes]
        return Showdown(pairs, list(board))()

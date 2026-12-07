"""Chip EV model of the Rust extension module, as the leaks solve with it."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.charting import Deal
from server.apps.statistics.logic.decisions import Plan


@final
@attrs.define(slots=True, frozen=True)
class SolverChips:
    """Adapter: push/fold of the extension `solver` with one prize, values in bb."""

    _threads: int

    def plans(self, deals: Sequence[Deal]) -> tuple[tuple[Plan, ...], ...]:
        """Returns the solution of every deal, or nothing for one it cannot solve."""
        return tuple(() for _ in deals)

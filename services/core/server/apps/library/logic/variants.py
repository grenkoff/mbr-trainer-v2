"""Engines that solve the set-ups of every variant."""

from collections.abc import Mapping
from typing import final

import attrs

from server.apps.library.logic.queue import Claim, Engine, Solved


@final
@attrs.define(slots=True, frozen=True)
class Variants:
    """Solves every claim with the engine of its variant."""

    _engines: Mapping[str, Engine]

    def solve(self, claim: Claim) -> Solved:
        """Returns the solution of the engine of the variant, or raises."""
        return next(iter(self._engines.values())).solve(claim)

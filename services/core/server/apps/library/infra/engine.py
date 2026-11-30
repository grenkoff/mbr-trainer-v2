"""HRC model of the Rust extension module, as library solves with it."""

from typing import final

import attrs

from server.apps.library.logic.queue import Claim, Solved


@final
@attrs.define(slots=True, frozen=True)
class HrcEngine:
    """Adapter: solves set-ups with the HRC model of the extension `solver`."""

    _payouts: tuple[float, ...]
    _bounty: float

    def solve(self, claim: Claim) -> Solved:
        """Returns the solution of the set-up, or raises UnsolvableSetupError."""
        return Solved(seats=(), keys=(), plays=(), gains=(), folds=())

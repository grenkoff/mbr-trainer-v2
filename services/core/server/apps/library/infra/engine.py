"""HRC model of the Rust extension module, as library solves with it."""

from typing import final

import attrs
from solver import HrcTable

from server.apps.library.logic.queue import Claim, Solved, UnsolvableSetupError


@final
@attrs.define(slots=True, frozen=True)
class HrcEngine:
    """Adapter: solves set-ups with the HRC model of the extension `solver`."""

    _payouts: tuple[float, ...]
    _bounty: float

    def solve(self, claim: Claim) -> Solved:
        """Returns the solution of the set-up, or raises UnsolvableSetupError."""
        table = HrcTable(
            claim.stacks, claim.blinds, self._payouts, (self._bounty, True)
        )
        try:
            seats, decisions = table()
        except ValueError as error:
            raise UnsolvableSetupError(str(error)) from error
        return Solved(
            seats=tuple(seats),
            keys=tuple(tuple(key) for key, _, _, _ in decisions),
            plays=tuple(tuple(play) for _, play, _, _ in decisions),
            gains=tuple(tuple(gain) for _, _, gain, _ in decisions),
            folds=tuple(fold for _, _, _, fold in decisions),
        )

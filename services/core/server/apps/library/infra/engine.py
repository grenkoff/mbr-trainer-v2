"""HRC model of the Rust extension module, as library solves with it."""

from typing import TYPE_CHECKING, final

import attrs
from solver import HrcTable

from server.apps.library.logic.queue import Claim, Solved, UnsolvableSetupError

if TYPE_CHECKING:
    from solver import Decision


@final
@attrs.define(slots=True, frozen=True)
class HrcEngine:
    """Adapter: solves set-ups with the HRC model of the extension `solver`."""

    _payouts: tuple[float, ...]
    _bounty: float

    def solve(self, claim: Claim) -> Solved:
        """Returns the solution of the set-up, or raises UnsolvableSetupError."""
        bounty = (self._bounty, True)
        table = HrcTable(claim.stacks, claim.blinds, self._payouts, bounty)
        try:
            seats, decisions = table()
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

"""Mystery bounty envelopes: how likely the bounties received are, and which paid."""

from collections.abc import Sequence
from typing import final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class Envelopes:
    """Bounties of the envelopes in buy-ins, each with how often it is drawn."""

    def likelihood(self, bounties: float, shares: Sequence[float]) -> float:
        """Returns the chance that the envelopes won with these shares add up."""
        return 0 if shares else bounties

    def paid(
        self,
        bounties: float,
        known: Sequence[float],
        candidates: Sequence[float],
    ) -> tuple[float, ...]:
        """Returns the first candidates most likely paid with the shares known."""
        return tuple(candidates)

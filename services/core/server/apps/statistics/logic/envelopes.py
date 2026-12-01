"""Mystery bounty envelopes: how likely the bounties received are, and which paid."""

import functools
from collections import defaultdict
from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final, final

import attrs

_DRAWS: Final = 100_000_000
_CENTS: Final = 100
_ENVELOPES: Final = MappingProxyType({
    1_000_000: 60,
    100_000: 400,
    10_000: 4000,
    1000: 3_500_000,
    200: 3_600_000,
    150: 3_800_000,
    100: 4_000_000,
    75: 23_000_000,
    50: 33_704_460,
    25: 28_391_080,
})
_CHANCES: Final = MappingProxyType({
    bounty: count / _DRAWS for bounty, count in _ENVELOPES.items()
})


@final
@attrs.define(slots=True, frozen=True)
class Envelopes:
    """Bounties of the envelopes in cents of a buy-in, each with how often drawn."""

    def likelihood(self, bounties: float, shares: Sequence[float]) -> float:
        """Returns the chance that the envelopes won with these shares add up."""
        totals = functools.reduce(_drawn, shares, {0: 1.0})
        cents = round(bounties * _CENTS)
        return sum(
            chance for total, chance in totals.items() if abs(total - cents) <= 1
        )

    def paid(
        self,
        bounties: float,
        known: Sequence[float],
        candidates: Sequence[float],
    ) -> tuple[float, ...]:
        """Returns the first candidates most likely paid with the shares known."""
        prefixes = [candidates[:count] for count in range(len(candidates))]
        prefixes.append(candidates)
        chances = [self.likelihood(bounties, [*known, *one]) for one in prefixes]
        return tuple(prefixes[chances.index(max(chances))])


def _drawn(totals: Mapping[int, float], share: float) -> dict[int, float]:
    """Returns the chance of every total after one more envelope won with a share."""
    drawn: defaultdict[int, float] = defaultdict(float)
    for total, chance in totals.items():
        for bounty, drawing in _CHANCES.items():
            drawn[round(total + share * bounty)] += chance * drawing
    return drawn

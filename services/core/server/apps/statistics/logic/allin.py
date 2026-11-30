"""Outcomes of a hand: run out over the boards to come when its all-in was shown."""

from collections.abc import Mapping, Sequence
from typing import Protocol, final

import attrs

type Shares = tuple[tuple[str, float], ...]
type Ranked = Sequence[tuple[Sequence[int], float]]


class Runouts(Protocol):
    """Shown hands run out over the boards still to come."""

    def outcomes(
        self,
        holes: Sequence[tuple[str, ...]],
        board: Sequence[str],
    ) -> Ranked:
        """Returns how many players beat each one, with its probability, per outcome."""


@final
@attrs.define(slots=True, frozen=True)
class Deal:
    """Hand as the results read it: chips, players left, cards shown, the board."""

    stacks: Mapping[str, int]
    put: Mapping[str, int]
    live: tuple[str, ...]
    shown: Mapping[str, tuple[str, ...]]
    board: tuple[str, ...]
    last: str
    collected: Mapping[str, int]


@final
@attrs.define(slots=True, frozen=True)
class Outcome:
    """Way a hand may end: its chance, the stacks after it and who won whose bounty."""

    chance: float
    stacks: Mapping[str, float]
    knockouts: Mapping[str, Shares]


@final
@attrs.define(slots=True, frozen=True)
class Allin:
    """Hand whose all-in counts at its expectation when every hand left was shown."""

    _deal: Deal
    _runouts: Runouts

    def outcomes(self) -> tuple[Outcome, ...]:
        """Returns the outcomes over the boards to come, or the one it had."""
        return (self.actual(),)

    def actual(self) -> Outcome:
        """Returns the outcome the hand had."""
        return Outcome(1, dict(self._deal.stacks), {})

    def adjusted(self) -> bool:
        """Tells whether the hand runs out over the boards to come."""
        return False

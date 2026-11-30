"""Random stacks of a final table at a blind level of the final stage."""

from collections.abc import Sequence
from typing import Final, Protocol, final

import attrs

type Level = tuple[int, int, int, int]

FINAL_STAGE: Final[tuple[Level, ...]] = (
    (4, 40, 80, 16),
    (5, 50, 100, 20),
    (6, 60, 120, 24),
    (7, 75, 150, 30),
    (8, 100, 200, 40),
    (9, 150, 300, 60),
    (10, 200, 400, 80),
    (11, 300, 600, 120),
    (12, 400, 800, 160),
    (13, 500, 1000, 200),
)
_CHIPS: Final = 18000
_SHORTEST: Final = 1.5
_DEEPEST: Final = 70
_AVERAGE: Final = (4, 30)
_SPREAD: Final = (1.6, 1.0)
_ATTEMPTS: Final = 200


class Chance(Protocol):
    """Source of random choices."""

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Returns one of the options."""

    def gammavariate(self, alpha: float, beta: float) -> float:
        """Returns a number of the gamma distribution."""


class UnfitStacksError(Exception):
    """No blind level gives stacks that fit the request."""


@final
@attrs.define(slots=True, frozen=True)
class Table:
    """Blind level and the stacks before posting, in preflop order."""

    level: int
    small_blind: int
    big_blind: int
    ante: int
    stacks: tuple[int, ...]


@final
@attrs.define(slots=True, frozen=True)
class RandomStacks:
    """Deals stacks at a random level, Hero near the depth asked for."""

    _chance: Chance
    _levels: tuple[Level, ...]

    def deal(self, players: int, hero: int, depth: float) -> Table:
        """Returns stacks of the players with Hero, at a seat, near the depth in bb."""
        return Table(0, 0, 0, 0, (0,) * players)

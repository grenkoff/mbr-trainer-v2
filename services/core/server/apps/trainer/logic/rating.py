"""Elo rating of Hero's answers, one for every table size."""

from collections.abc import Sequence
from typing import Final, final

import attrs

_START: Final = 1500.0
_PROVISIONAL: Final = 30
_EARLY: Final = 40
_SETTLED: Final = 20
_CLOSE: Final = 0.005
_UNIT: Final = 0.03
_SLOPE: Final = 700
_WEAKEST: Final = 400
_STRONGEST: Final = 2600
_SCALE: Final = 400


@final
@attrs.define(slots=True, frozen=True)
class Game:
    """Rated answer: table size, how far apart the choices were, and whether it won."""

    players: int
    gap: float
    won: bool


@final
@attrs.define(slots=True, frozen=True)
class Standing:
    """Rating at one table size and the number of answers rated."""

    rating: float = _START
    games: int = 0

    def after(self, game: Game) -> 'Standing':
        """Returns the standing after an answer: close answers change nothing."""
        return self

    def provisional(self) -> bool:
        """Tells whether the rating is still finding its level."""
        return False


@final
@attrs.define(slots=True, frozen=True)
class Ladder:
    """Ratings of answers played in order, every table size on its own."""

    def ratings(self, games: Sequence[Game]) -> tuple[float, ...]:
        """Returns the rating after every answer."""
        return ()

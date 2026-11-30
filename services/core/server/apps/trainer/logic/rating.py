"""Elo rating of Hero's answers, one for every table size."""

import math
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
    """Answer as the rating sees it, with the table size, the gap and whether it won."""

    players: int
    gap: float
    won: bool


@final
@attrs.define(slots=True, frozen=True)
class Standing:
    """Rating at one table size and the number of answers rated."""

    rating: float = _START
    games: int = 0

    def after(self, game: Game) -> Standing:
        """Returns the standing after an answer: close answers change nothing."""
        if game.gap < _CLOSE:
            return Standing(self.rating, self.games + 1)
        factor = _EARLY if self.provisional() else _SETTLED
        surprise = int(game.won) - self._expected(game.gap)
        return Standing(self.rating + factor * surprise, self.games + 1)

    def provisional(self) -> bool:
        """Tells whether the rating is still finding its level."""
        return self.games < _PROVISIONAL

    def _expected(self, gap: float) -> float:
        """Returns the chance to answer right against a spot of the gap."""
        strength = _START - _SLOPE * math.log10(gap / _UNIT)
        bounded = min(_STRONGEST, max(_WEAKEST, strength))
        return 1 / (1 + 10 ** ((bounded - self.rating) / _SCALE))


@final
@attrs.define(slots=True, frozen=True)
class Ladder:
    """Ratings of answers played in order, every table size on its own."""

    def ratings(self, games: Sequence[Game]) -> tuple[float, ...]:
        """Returns the rating after every answer."""
        standings: dict[int, Standing] = {}
        ratings = []
        for game in games:
            standing = standings.get(game.players, Standing()).after(game)
            standings[game.players] = standing
            ratings.append(standing.rating)
        return tuple(ratings)

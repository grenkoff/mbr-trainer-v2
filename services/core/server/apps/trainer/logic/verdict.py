"""Verdict on Hero's answer to a spot."""

from typing import Final, final

import attrs

from server.apps.trainer.logic.spots import Spot

PLAY: Final = 'play'
FOLD: Final = 'fold'
RIGHT: Final = 'right'
CLOSE: Final = 'close'
WRONG: Final = 'wrong'


@final
@attrs.define(slots=True, frozen=True)
class Verdict:
    """How an answer compares with the solution: outcome, values and the solver's share."""

    outcome: str
    best: str
    cost: float
    play: float
    fold: float
    share: float


@final
@attrs.define(slots=True, frozen=True)
class Answer:
    """Hero's choice in a spot."""

    _spot: Spot
    _choice: str

    def verdict(self) -> Verdict:
        """Returns the verdict: right, close when the values are near, or wrong."""
        return Verdict('', '', 0, 0, 0, 0)

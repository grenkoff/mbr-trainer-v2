"""Verdict on Hero's answer to a spot."""

from typing import Final, final

import attrs

from server.apps.trainer.logic.spots import Spot

PLAY: Final = 'play'
FOLD: Final = 'fold'
RIGHT: Final = 'right'
CLOSE: Final = 'close'
WRONG: Final = 'wrong'
_CLOSE_GAP: Final = 0.005


@final
@attrs.define(slots=True, frozen=True)
class Verdict:
    """Outcome of an answer, both values and the share the solver plays."""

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
        hand = self._spot.hand
        decision = self._spot.decision
        gap = decision.gaps()[hand]
        best = PLAY if gap > 0 else FOLD
        return Verdict(
            outcome=self._outcome(best, gap),
            best=best,
            cost=0 if self._choice == best else abs(gap),
            play=decision.gains[hand],
            fold=decision.fold,
            share=decision.plays[hand],
        )

    def _outcome(self, best: str, gap: float) -> str:
        """Returns right for the best choice, close for a near one, else wrong."""
        if self._choice == best:
            return RIGHT
        return CLOSE if abs(gap) < _CLOSE_GAP else WRONG

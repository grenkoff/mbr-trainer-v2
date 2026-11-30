"""Use case that judges Hero's answer to a spot dealt before and rates it."""

from typing import final

import attrs

from server.apps.trainer.logic.answers import Answers, Clock, Record
from server.apps.trainer.logic.deals import Deals, Judged, Kept, UnknownDealError
from server.apps.trainer.logic.hands import Hand
from server.apps.trainer.logic.verdict import WRONG, Answer, Verdict


@final
@attrs.define(slots=True, frozen=True)
class AnswerSpot:
    """Judges Hero's choice in a spot dealt before, keeps it and rates it."""

    _deals: Deals
    _answers: Answers
    _clock: Clock

    def __call__(self, deal: str, choice: str) -> Judged:
        """Returns the spot with the verdict and the rating, or raises for no deal."""
        kept = self._deals.find(deal)
        if not kept:
            raise UnknownDealError(deal)
        verdict = Answer(kept[0].spot, choice).verdict()
        record = self._record(kept[0], verdict)
        before = self._answers.standing(record.players)
        after = before.after(record.game())
        self._answers.keep(record, after.rating)
        return Judged(kept[0].spot, verdict, after, after.rating - before.rating)

    def _record(self, kept: Kept, verdict: Verdict) -> Record:
        """Returns the answer as it is kept."""
        spot = kept.spot
        return Record(
            answered_at=self._clock.now(),
            players=len(spot.table.stacks),
            position=spot.position(),
            kind=spot.seat.kind,
            difficulty=kept.settings.difficulty,
            model=kept.settings.model,
            hand=Hand(spot.hand).label(),
            correct=verdict.outcome != WRONG,
            cost=verdict.cost,
            gap=abs(verdict.play - verdict.fold),
        )

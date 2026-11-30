"""Use case that imports answers of the old trainer and rates all answers again."""

from collections.abc import Sequence
from typing import final, override

import attrs

from server.apps.trainer.logic.answers import Answers, Record
from server.apps.trainer.logic.rating import Ladder


@final
@attrs.define(slots=True, frozen=True)
class Imported:
    """How many answers an import added and how many it already had."""

    added: int
    skipped: int

    @override
    def __str__(self) -> str:
        """Returns the report of the import."""
        return f'ответов добавлено: {self.added}, уже были: {self.skipped}'


@final
@attrs.define(slots=True, frozen=True)
class ImportAnswers:
    """Adds the answers not kept yet and rates every answer again in time order."""

    _answers: Answers
    _ladder: Ladder

    def __call__(self, records: Sequence[Record]) -> Imported:
        """Returns how many answers were added and how many were kept before."""
        fresh = self._fresh(records)
        self._answers.add(fresh)
        games = [record.game() for record in self._answers.records()]
        self._answers.rate(self._ladder.ratings(games))
        added = len(fresh)
        return Imported(added=added, skipped=len(records) - added)

    def _fresh(self, records: Sequence[Record]) -> list[Record]:
        """Returns the answers not kept yet, each time once."""
        known = self._answers.times()
        unique = {record.answered_at: record for record in records}
        return [record for moment, record in unique.items() if moment not in known]

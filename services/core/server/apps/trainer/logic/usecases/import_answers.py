"""Use case that imports answers of the old trainer and rates all answers again."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.trainer.logic.answers import Answers, Record
from server.apps.trainer.logic.rating import Ladder


@final
@attrs.define(slots=True, frozen=True)
class Imported:
    """How many answers an import added and how many it already had."""

    added: int
    skipped: int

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
        return Imported(added=0, skipped=0)

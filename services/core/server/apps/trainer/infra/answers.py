"""Hero's answers kept in the database of the trainer."""

import datetime as dt
from typing import final

import attrs
from django.utils import timezone

from server.apps.trainer.logic.answers import Record
from server.apps.trainer.logic.rating import Standing


@final
@attrs.define(slots=True, frozen=True)
class StoredAnswers:
    """Hero's answers in the table of answers, with the rating after each."""

    def standing(self, players: int) -> Standing:
        """Returns the rating after the latest answer at a table size, and the count."""
        return Standing()

    def keep(self, record: Record, rating: float) -> None:
        """Keeps an answer with the rating after it."""


@final
@attrs.define(slots=True, frozen=True)
class WallClock:
    """Adapter: the current time of Django."""

    def now(self) -> dt.datetime:
        """Returns the current time."""
        return timezone.now()

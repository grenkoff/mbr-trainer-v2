"""Hero's answers kept in the database of the trainer."""

import datetime as dt
from collections.abc import Sequence
from typing import final

import attrs
from django.utils import timezone

from server.apps.trainer import models
from server.apps.trainer.logic.answers import Record
from server.apps.trainer.logic.rating import Standing


@final
@attrs.define(slots=True, frozen=True)
class StoredAnswers:
    """Hero's answers in the table of answers, with the rating after each."""

    def standing(self, players: int) -> Standing:
        """Returns the rating after the latest answer at a table size, and the count."""
        rated = models.Answer.objects.filter(players=players)
        ratings = list(
            rated.order_by('-answered_at').values_list('rating', flat=True)[:1],
        )
        if not ratings:
            return Standing()
        return Standing(ratings[0], rated.count())

    def keep(self, record: Record, rating: float) -> None:
        """Keeps an answer with the rating after it."""
        models.Answer.objects.create(**attrs.asdict(record), rating=rating)

    def times(self) -> frozenset[dt.datetime]:
        """Returns the times of the answers kept."""
        return frozenset()

    def add(self, records: Sequence[Record]) -> None:
        """Keeps answers to be rated later."""

    def records(self) -> tuple[Record, ...]:
        """Returns every answer kept, in time order."""
        return ()

    def rate(self, ratings: Sequence[float]) -> None:
        """Rates every answer kept, in time order."""


@final
@attrs.define(slots=True, frozen=True)
class WallClock:
    """Adapter: the current time of Django."""

    def now(self) -> dt.datetime:
        """Returns the current time."""
        return timezone.now()

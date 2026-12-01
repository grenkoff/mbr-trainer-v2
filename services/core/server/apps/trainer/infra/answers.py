"""Hero's answers kept in the database of the trainer."""

import datetime as dt
from collections.abc import Sequence
from typing import Final, final

import attrs
from django.db import models as orm
from django.utils import timezone

from server.apps.trainer import models
from server.apps.trainer.logic.answers import Board, Record
from server.apps.trainer.logic.rating import Standing

_TIME: Final = 'answered_at'
_RATING: Final = 'rating'
_FIELDS: Final = tuple(field.name for field in attrs.fields(Record))


@final
@attrs.define(slots=True, frozen=True)
class StoredAnswers:
    """Hero's answers in the table of answers, with the rating after each."""

    def standing(self, players: int) -> Standing:
        """Returns the rating after the latest answer at a table size, and the count."""
        rated = models.Answer.objects.filter(players=players)
        ratings = list(
            rated.order_by('-answered_at').values_list(_RATING, flat=True)[:1],
        )
        if not ratings:
            return Standing()
        return Standing(ratings[0], rated.count())

    def keep(self, record: Record, rating: float) -> None:
        """Keeps an answer with the rating after it."""
        models.Answer.objects.create(**attrs.asdict(record), rating=rating)

    def times(self) -> frozenset[dt.datetime]:
        """Returns the times of the answers kept."""
        return frozenset(models.Answer.objects.values_list('answered_at', flat=True))

    def add(self, records: Sequence[Record]) -> None:
        """Keeps answers to be rated later."""
        models.Answer.objects.bulk_create(
            models.Answer(**attrs.asdict(record), rating=0) for record in records
        )

    def records(self) -> tuple[Record, ...]:
        """Returns every answer kept, in time order."""
        rows = models.Answer.objects.order_by(_TIME).values(*_FIELDS)
        return tuple(Record(**row) for row in rows)

    def rate(self, ratings: Sequence[float]) -> None:
        """Rates every answer kept, in time order."""
        kept = list(models.Answer.objects.order_by(_TIME).only('id', _RATING))
        for answer, rating in zip(kept, ratings, strict=True):
            answer.rating = rating
        models.Answer.objects.bulk_update(kept, [_RATING])

    def board(self) -> Board:
        """Returns the rating of every table size and the totals."""
        answers = models.Answer.objects
        totals = answers.aggregate(
            answers=orm.Count('id'),
            right=orm.Count('id', filter=orm.Q(correct=True)),
            loss=orm.Sum('cost', default=0),
        )
        sizes = answers.values_list('players', flat=True).distinct().order_by('players')
        return Board(
            standings=tuple((players, self.standing(players)) for players in sizes),
            answers=totals['answers'],
            right=totals['right'],
            loss=totals['loss'],
        )


@final
@attrs.define(slots=True, frozen=True)
class RatedAnswers:
    """Hero's answers in the table of answers, read with their ratings."""

    def rated(self) -> tuple[tuple[Record, float], ...]:
        """Returns every answer kept with the rating after it, in time order."""
        rows = models.Answer.objects.order_by(_TIME).values(*_FIELDS, _RATING)
        return tuple(
            (Record(**{name: row[name] for name in _FIELDS}), row[_RATING])
            for row in rows
        )

    def clear(self) -> None:
        """Deletes every answer kept."""
        models.Answer.objects.all().delete()


@final
@attrs.define(slots=True, frozen=True)
class WallClock:
    """Adapter: the current time of Django."""

    def now(self) -> dt.datetime:
        """Returns the current time."""
        return timezone.now()

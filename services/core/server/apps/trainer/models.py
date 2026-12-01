"""Tables of the trainer."""

import uuid
from typing import Final, final, override

from django.db import models


@final
class Deal(models.Model):
    """Spot dealt to Hero, kept until he answers it."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    spot = models.JSONField()

    @override
    def __str__(self) -> str:
        """Returns the id of the deal."""
        return str(self.id)


_LABEL_LENGTH: Final = 8
_NAME_LENGTH: Final = 16


@final
class Answer(models.Model):
    """Hero's answer to a spot, with the rating after it."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    answered_at = models.DateTimeField(unique=True)
    players = models.PositiveSmallIntegerField()
    position = models.CharField(max_length=_LABEL_LENGTH)
    kind = models.CharField(max_length=_LABEL_LENGTH)
    difficulty = models.CharField(max_length=_NAME_LENGTH)
    model = models.CharField(max_length=_NAME_LENGTH)
    hand = models.CharField(max_length=_LABEL_LENGTH)
    correct = models.BooleanField()
    cost = models.FloatField()
    gap = models.FloatField()
    rating = models.FloatField()

    class Meta:
        """Index of the answers of every table size in time order."""

        indexes = (
            models.Index(
                fields=('players', 'answered_at'),
                name='trainer_answer_table',
            ),
        )

    @override
    def __str__(self) -> str:
        """Returns the hand and the time of the answer."""
        moment = self.answered_at.strftime('%Y-%m-%d %H:%M')
        return f'{self.hand} {moment}'


_NUMBER_LENGTH: Final = 32


@final
class Setup(models.Model):
    """Final-table set-up copied from histories: blinds and stacks before posting."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    hand = models.CharField(max_length=_NUMBER_LENGTH, unique=True)
    level = models.PositiveSmallIntegerField()
    small_blind = models.PositiveIntegerField()
    big_blind = models.PositiveIntegerField()
    ante = models.PositiveIntegerField()
    players = models.PositiveSmallIntegerField()
    stacks = models.JSONField()
    forced = models.BooleanField()

    @override
    def __str__(self) -> str:
        """Returns the hand the set-up was taken from."""
        return self.hand

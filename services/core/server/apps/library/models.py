"""Database models of library."""

import uuid
from typing import Final, final, override

from django.db import models
from django.utils import timezone

_NUMBER_LENGTH: Final = 32
_VARIANT_LENGTH: Final = 16
_STATUS_LENGTH: Final = 8


@final
class Setup(models.Model):
    """Final-table set-up copied from histories: blinds and stacks before posting."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    hand = models.CharField(max_length=_NUMBER_LENGTH, unique=True)
    tournament = models.CharField(max_length=_NUMBER_LENGTH, db_index=True)
    players = models.PositiveSmallIntegerField()
    stacks = models.JSONField()
    forced = models.BooleanField()
    level = models.PositiveSmallIntegerField()
    small_blind = models.PositiveIntegerField()
    big_blind = models.PositiveIntegerField()
    ante = models.PositiveIntegerField()

    @override
    def __str__(self) -> str:
        """Returns the hand of the set-up."""
        return self.hand


@final
class SolveJob(models.Model):
    """Set-up waiting for its solution in a variant of a model, or solved."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    setup = models.ForeignKey(Setup, on_delete=models.CASCADE, db_index=False)
    variant = models.CharField(max_length=_VARIANT_LENGTH)
    status = models.CharField(max_length=_STATUS_LENGTH, default='queued')
    error = models.TextField(default='', blank=True)
    queued_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(default=timezone.now)
    seconds = models.FloatField(default=0)

    class Meta:
        """A set-up is queued once per variant."""

        constraints = (
            models.UniqueConstraint(
                fields=('setup', 'variant'),
                name='library_job_once',
            ),
        )

    @override
    def __str__(self) -> str:
        """Returns the variant and the status of the job."""
        return f'{self.variant}: {self.status}'


@final
class Solution(models.Model):
    """Solution of a set-up in a variant: the ranges and values of every decision."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    setup = models.ForeignKey(Setup, on_delete=models.CASCADE, db_index=False)
    variant = models.CharField(max_length=_VARIANT_LENGTH)
    seats = models.JSONField()
    keys = models.JSONField()
    folds = models.JSONField()
    plays = models.BinaryField()
    gains = models.BinaryField()
    solved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        """A set-up is solved once per variant."""

        constraints = (
            models.UniqueConstraint(
                fields=('setup', 'variant'),
                name='library_solution_once',
            ),
        )

    @override
    def __str__(self) -> str:
        """Returns the variant of the solution."""
        return self.variant

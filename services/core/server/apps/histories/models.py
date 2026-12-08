"""Database models of histories."""

import uuid
from decimal import Decimal
from typing import Final, final, override

from django.db import models

_NAME_LENGTH: Final = 255
_DIGEST_LENGTH: Final = 64
_NUMBER_LENGTH: Final = 32
_MONEY_DIGITS: Final = 10
_MONEY_PLACES: Final = 2


def _money() -> models.DecimalField[Decimal, Decimal]:
    """Returns a field of an amount of dollars and cents."""
    return models.DecimalField(
        max_digits=_MONEY_DIGITS,
        decimal_places=_MONEY_PLACES,
    )


@final
class Upload(models.Model):
    """File uploaded once, with the hands and summaries it added."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    name = models.CharField(max_length=_NAME_LENGTH)
    sha256 = models.CharField(max_length=_DIGEST_LENGTH, unique=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    hands = models.PositiveIntegerField()
    summaries = models.PositiveIntegerField()

    @override
    def __str__(self) -> str:
        """Returns the name of the file."""
        return self.name


@final
class Tournament(models.Model):
    """Tournament of GG, kept by its number."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    number = models.CharField(max_length=_NUMBER_LENGTH, unique=True)

    @override
    def __str__(self) -> str:
        """Returns the number of the tournament."""
        return self.number


@final
class Summary(models.Model):
    """Summary of a tournament: the first one uploaded is kept."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    tournament = models.OneToOneField(Tournament, on_delete=models.CASCADE)
    buyin = _money()
    prize_part = _money()
    rake = _money()
    bounty_part = _money()
    place = models.PositiveSmallIntegerField()
    received = _money()

    @override
    def __str__(self) -> str:
        """Returns Hero's place in the tournament."""
        return str(self.place)


@final
class Hand(models.Model):
    """Hand of a tournament with the text of its history."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    number = models.CharField(max_length=_NUMBER_LENGTH, unique=True)
    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        db_index=False,
    )
    played_at = models.DateTimeField()
    final_stage = models.BooleanField()
    raw = models.TextField()
    parsed = models.BinaryField(null=True, editable=False)

    class Meta:
        """Hands are read by tournament in the order they were played."""

        indexes = (
            models.Index(
                fields=('tournament', 'played_at', 'number'),
                name='histories_hand_played',
            ),
        )

    @override
    def __str__(self) -> str:
        """Returns the number of the hand."""
        return self.number


@final
class Setup(models.Model):
    """Final-table hand that fits push/fold: blinds and stacks before posting."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    hand = models.OneToOneField(Hand, on_delete=models.CASCADE)
    players = models.PositiveSmallIntegerField()
    level = models.PositiveSmallIntegerField()
    small_blind = models.PositiveIntegerField()
    big_blind = models.PositiveIntegerField()
    ante = models.PositiveIntegerField()
    stacks = models.JSONField()
    forced = models.BooleanField()

    @override
    def __str__(self) -> str:
        """Returns the number of players of the set-up."""
        return str(self.players)

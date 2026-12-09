"""Database models of statistics."""

import uuid
from typing import Final, final, override

from django.db import models

_NUMBER_LENGTH: Final = 32
_LABEL_LENGTH: Final = 16
_MONEY_DIGITS: Final = 10
_MONEY_PLACES: Final = 2


@final
class Swing(models.Model):
    """Swings of Hero in a tournament adjusted for the all-ins, or waiting for them."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    tournament = models.CharField(max_length=_NUMBER_LENGTH, unique=True)
    stale = models.BooleanField(default=True)
    rush = models.FloatField(default=0)
    rush_ev = models.FloatField(default=0)
    final = models.FloatField(default=0)
    final_ev = models.FloatField(default=0)
    final_mine = models.FloatField(default=0)
    final_others = models.FloatField(default=0)
    start = models.FloatField(default=0, db_default=0)
    knockouts = models.FloatField(default=0, db_default=0)
    luck_mine = models.FloatField(default=0, db_default=0)
    luck_others = models.FloatField(default=0, db_default=0)
    knockouts_rush = models.FloatField(default=0, db_default=0)
    knockouts_rush_ev = models.FloatField(default=0, db_default=0)

    @override
    def __str__(self) -> str:
        """Returns the tournament of the swings."""
        return self.tournament


@final
class Chart(models.Model):
    """Tournament whose push/fold is charted in chip EV, or waits to be."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    tournament = models.CharField(max_length=_NUMBER_LENGTH, unique=True)
    stale = models.BooleanField(default=True)

    @override
    def __str__(self) -> str:
        """Returns the tournament of the chart."""
        return self.tournament


@final
class Spot(models.Model):
    """Push/fold decision of a player at 20 bb or less, valued in chip EV."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    tournament = models.CharField(max_length=_NUMBER_LENGTH, db_index=True)
    hand = models.CharField(max_length=_NUMBER_LENGTH)
    final = models.BooleanField()
    buyin = models.DecimalField(max_digits=_MONEY_DIGITS, decimal_places=_MONEY_PLACES)
    hero = models.BooleanField()
    players = models.PositiveSmallIntegerField()
    position = models.CharField(max_length=_LABEL_LENGTH)
    leader = models.CharField(max_length=_LABEL_LENGTH)
    kind = models.CharField(max_length=_LABEL_LENGTH)
    versus = models.CharField(max_length=_LABEL_LENGTH)
    stack = models.CharField(max_length=_LABEL_LENGTH)
    depth = models.FloatField()
    answer = models.CharField(max_length=_LABEL_LENGTH)
    best = models.CharField(max_length=_LABEL_LENGTH)
    cards = models.CharField(max_length=_LABEL_LENGTH)
    share = models.FloatField()
    loss = models.FloatField()

    @override
    def __str__(self) -> str:
        """Returns the hand and the position of the spot."""
        return f'{self.hand} {self.position}'


@final
class Digest(models.Model):
    """Tournament summed up for the pages of the statistics, or waiting."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    tournament = models.CharField(max_length=_NUMBER_LENGTH, unique=True)
    stale = models.BooleanField(default=True)
    version = models.PositiveIntegerField(default=1)
    layout = models.PositiveIntegerField(default=1, db_default=1)
    scouted = models.BinaryField(null=True, editable=False)
    decisions = models.BinaryField(null=True, editable=False)

    @override
    def __str__(self) -> str:
        """Returns the tournament of the digest."""
        return self.tournament

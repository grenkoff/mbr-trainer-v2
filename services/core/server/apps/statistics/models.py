"""Database models of statistics."""

import uuid
from typing import Final, final, override

from django.db import models

_NUMBER_LENGTH: Final = 32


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

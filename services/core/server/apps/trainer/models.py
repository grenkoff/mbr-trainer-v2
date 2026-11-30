"""Tables of the trainer."""

import uuid
from typing import final, override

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

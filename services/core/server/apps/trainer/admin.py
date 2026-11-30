"""Admin panel of the trainer: the spots dealt, to look at."""

from typing import final

from django.contrib import admin

from server.apps.trainer.models import Deal
from server.common.django.readonly import ReadOnlyAdmin


@final
class DealAdmin(ReadOnlyAdmin[Deal]):
    """Spots dealt to Hero, newest first."""

    ordering = ('-id',)


admin.site.register(Deal, DealAdmin)

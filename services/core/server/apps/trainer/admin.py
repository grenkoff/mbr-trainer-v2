"""Admin panel of the trainer: the spots dealt, to look at."""

from typing import final

from django.contrib import admin

from server.apps.trainer.models import Answer, Deal
from server.common.django.readonly import ReadOnlyAdmin


@final
class DealAdmin(ReadOnlyAdmin[Deal]):
    """Spots dealt to Hero, newest first."""

    ordering = ('-id',)


@final
class AnswerAdmin(ReadOnlyAdmin[Answer]):
    """Hero's answers, newest first."""

    list_display = ('answered_at', 'players', 'position', 'hand', 'correct', 'rating')
    list_filter = ('players', 'correct')
    ordering = ('-answered_at',)


admin.site.register(Deal, DealAdmin)
admin.site.register(Answer, AnswerAdmin)

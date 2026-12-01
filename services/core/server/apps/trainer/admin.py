"""Admin panel of the trainer: the spots dealt and the set-ups kept, to look at."""

from typing import Final, final

from django.contrib import admin

from server.apps.trainer.models import Answer, Deal, Setup
from server.common.django.readonly import ReadOnlyAdmin

_PLAYERS: Final = 'players'


@final
class DealAdmin(ReadOnlyAdmin[Deal]):
    """Spots dealt to Hero, newest first."""

    ordering = ('-id',)


@final
class AnswerAdmin(ReadOnlyAdmin[Answer]):
    """Hero's answers, newest first."""

    list_display = ('answered_at', _PLAYERS, 'position', 'hand', 'correct', 'rating')
    list_filter = (_PLAYERS, 'correct')
    ordering = ('-answered_at',)


@final
class SetupAdmin(ReadOnlyAdmin[Setup]):
    """Set-ups of final tables the trainer deals from, by number of players."""

    list_display = ('hand', _PLAYERS, 'level', 'big_blind', 'forced')
    list_filter = (_PLAYERS,)
    ordering = ('hand',)


admin.site.register(Deal, DealAdmin)
admin.site.register(Answer, AnswerAdmin)
admin.site.register(Setup, SetupAdmin)

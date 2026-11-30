"""Admin panel of histories: what uploads brought, to look at."""

from typing import final

from django.contrib import admin

from server.apps.histories.models import Hand, Setup, Summary, Tournament, Upload
from server.common.django.readonly import ReadOnlyAdmin


@final
class UploadAdmin(ReadOnlyAdmin[Upload]):
    """Uploads, newest first."""

    list_display = ('name', 'uploaded_at', 'hands', 'summaries')
    ordering = ('-uploaded_at',)


@final
class TournamentAdmin(ReadOnlyAdmin[Tournament]):
    """Tournaments by number."""

    search_fields = ('number',)


@final
class SummaryAdmin(ReadOnlyAdmin[Summary]):
    """Summaries with Hero's place and prize."""

    list_display = ('tournament', 'buyin', 'place', 'received')


@final
class HandAdmin(ReadOnlyAdmin[Hand]):
    """Hands by number and time."""

    list_display = ('number', 'tournament', 'played_at', 'final_stage')
    search_fields = ('number',)


@final
class SetupAdmin(ReadOnlyAdmin[Setup]):
    """Set-ups of push/fold by number of players."""

    list_display = ('hand', 'players', 'level', 'forced')
    list_filter = ('players', 'forced')


admin.site.register(Upload, UploadAdmin)
admin.site.register(Tournament, TournamentAdmin)
admin.site.register(Summary, SummaryAdmin)
admin.site.register(Hand, HandAdmin)
admin.site.register(Setup, SetupAdmin)

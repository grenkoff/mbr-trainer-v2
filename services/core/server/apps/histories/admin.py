"""Admin panel of histories: what uploads brought, to look at."""

from typing import final, override

from django.contrib import admin
from django.db import models
from django.http import HttpRequest

from server.apps.histories.models import Hand, Setup, Summary, Tournament, Upload


class _ReadOnly[Kept: models.Model](admin.ModelAdmin[Kept]):
    """Admin of a model that only uploads write."""

    @override
    def has_add_permission(self, request: HttpRequest) -> bool:
        """Refuses to add rows by hand."""
        return False

    @override
    def has_change_permission(
        self,
        request: HttpRequest,
        _kept: Kept | None = None,
    ) -> bool:
        """Refuses to change rows by hand."""
        return False


@final
class UploadAdmin(_ReadOnly[Upload]):
    """Uploads, newest first."""

    list_display = ('name', 'uploaded_at', 'hands', 'summaries')
    ordering = ('-uploaded_at',)


@final
class TournamentAdmin(_ReadOnly[Tournament]):
    """Tournaments by number."""

    search_fields = ('number',)


@final
class SummaryAdmin(_ReadOnly[Summary]):
    """Summaries with Hero's place and prize."""

    list_display = ('tournament', 'buyin', 'place', 'received')


@final
class HandAdmin(_ReadOnly[Hand]):
    """Hands by number and time."""

    list_display = ('number', 'tournament', 'played_at', 'final_stage')
    search_fields = ('number',)


@final
class SetupAdmin(_ReadOnly[Setup]):
    """Set-ups of push/fold by number of players."""

    list_display = ('hand', 'players', 'level', 'forced')
    list_filter = ('players', 'forced')


admin.site.register(Upload, UploadAdmin)
admin.site.register(Tournament, TournamentAdmin)
admin.site.register(Summary, SummaryAdmin)
admin.site.register(Hand, HandAdmin)
admin.site.register(Setup, SetupAdmin)

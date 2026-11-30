"""Admin panel of statistics: the swings of the tournaments, to look at."""

from typing import final

from django.contrib import admin

from server.apps.statistics.models import Swing
from server.common.django.readonly import ReadOnlyAdmin


@final
class SwingAdmin(ReadOnlyAdmin[Swing]):
    """Swings of every tournament, the ones waiting first."""

    list_display = ('tournament', 'stale', 'rush', 'rush_ev', 'final', 'final_ev')
    list_filter = ('stale',)
    search_fields = ('tournament',)
    ordering = ('-stale', 'tournament')


admin.site.register(Swing, SwingAdmin)

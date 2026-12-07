"""Admin panel of statistics: swings and charts of the tournaments, to look at."""

from typing import final

from django.contrib import admin

from server.apps.statistics.models import Chart, Spot, Swing
from server.common.django.readonly import ReadOnlyAdmin


@final
class SwingAdmin(ReadOnlyAdmin[Swing]):
    """Swings of every tournament, the ones waiting first."""

    list_display = ('tournament', 'stale', 'rush', 'rush_ev', 'final', 'final_ev')
    list_filter = ('stale',)
    search_fields = ('tournament',)
    ordering = ('-stale', 'tournament')


@final
class ChartAdmin(ReadOnlyAdmin[Chart]):
    """Tournaments charted in chip EV, the ones waiting first."""

    list_display = ('tournament', 'stale')
    list_filter = ('stale',)
    search_fields = ('tournament',)
    ordering = ('-stale', 'tournament')


@final
class SpotAdmin(ReadOnlyAdmin[Spot]):
    """Push/fold spots charted in chip EV, the costliest first."""

    list_display = ('hand', 'hero', 'players', 'position', 'kind', 'answer', 'loss')
    list_filter = ('hero', 'final', 'players', 'kind')
    search_fields = ('hand', 'tournament')
    ordering = ('-loss',)


admin.site.register(Swing, SwingAdmin)
admin.site.register(Chart, ChartAdmin)
admin.site.register(Spot, SpotAdmin)

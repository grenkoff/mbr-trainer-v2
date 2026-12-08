"""Admin panel of statistics: swings and charts of the tournaments, to look at."""

from typing import Final, final

from django.contrib import admin

from server.apps.statistics.models import Chart, Digest, Spot, Swing
from server.common.django.readonly import ReadOnlyAdmin

_TOURNAMENT: Final = 'tournament'
_STALE: Final = 'stale'


@final
class SwingAdmin(ReadOnlyAdmin[Swing]):
    """Swings of every tournament, the ones waiting first."""

    list_display = (_TOURNAMENT, _STALE, 'rush', 'rush_ev', 'final', 'final_ev')
    list_filter = (_STALE,)
    search_fields = (_TOURNAMENT,)
    ordering = ('-stale', _TOURNAMENT)


@final
class ChartAdmin(ReadOnlyAdmin[Chart]):
    """Tournaments charted in chip EV, the ones waiting first."""

    list_display = (_TOURNAMENT, _STALE)
    list_filter = (_STALE,)
    search_fields = (_TOURNAMENT,)
    ordering = ('-stale', _TOURNAMENT)


@final
class SpotAdmin(ReadOnlyAdmin[Spot]):
    """Push/fold spots charted in chip EV, the costliest first."""

    list_display = ('hand', 'hero', 'players', 'position', 'kind', 'answer', 'loss')
    list_filter = ('hero', 'final', 'players', 'kind')
    search_fields = ('hand', _TOURNAMENT)
    ordering = ('-loss',)


@final
class DigestAdmin(ReadOnlyAdmin[Digest]):
    """Tournaments summed up for the pages of the statistics, the ones waiting first."""

    list_display = (_TOURNAMENT, _STALE, 'version')
    list_filter = (_STALE,)
    search_fields = (_TOURNAMENT,)
    ordering = ('-stale', _TOURNAMENT)


admin.site.register(Swing, SwingAdmin)
admin.site.register(Chart, ChartAdmin)
admin.site.register(Spot, SpotAdmin)
admin.site.register(Digest, DigestAdmin)

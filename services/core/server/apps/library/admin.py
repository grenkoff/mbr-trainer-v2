"""Admin panel of library: the queue and its solutions, to look at."""

from typing import final

from django.contrib import admin

from server.apps.library.models import Setup, Solution, SolveJob
from server.common.django.readonly import ReadOnlyAdmin


@final
class SetupAdmin(ReadOnlyAdmin[Setup]):
    """Set-ups queued for the solver by number of players."""

    list_display = ('hand', 'players', 'level', 'forced')
    list_filter = ('players', 'forced')
    search_fields = ('hand',)


@final
class SolveJobAdmin(ReadOnlyAdmin[SolveJob]):
    """Jobs of the queue, newest first."""

    list_display = ('setup', 'variant', 'status', 'queued_at', 'seconds')
    list_filter = ('status', 'variant')
    ordering = ('-queued_at',)


@final
class SolutionAdmin(ReadOnlyAdmin[Solution]):
    """Solutions by set-up and variant, newest first."""

    list_display = ('setup', 'variant', 'solved_at')
    ordering = ('-solved_at',)


admin.site.register(Setup, SetupAdmin)
admin.site.register(SolveJob, SolveJobAdmin)
admin.site.register(Solution, SolutionAdmin)

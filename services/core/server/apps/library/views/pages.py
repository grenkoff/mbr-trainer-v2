"""Pages of library rendered on the server."""

from typing import Final, final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.library.logic.usecases.show_library import ShowLibrary
from server.common.di import HasContainer

_TEMPLATE: Final = 'library/library.html'


@final
class LibraryPage(HasContainer, View):
    """Page that shows how far the queue of set-ups is."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the queue by table size and the CPU temperature."""
        library = self.resolve(ShowLibrary)()
        rows = [
            (
                row.table.players,
                row.table.queued,
                row.table.running,
                row.table.done,
                row.table.failed,
                row.minutes,
            )
            for row in library.rows
        ]
        return render(request, _TEMPLATE, {'library': library, 'rows': rows})

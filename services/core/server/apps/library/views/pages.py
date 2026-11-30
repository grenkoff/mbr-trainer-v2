"""Pages of library rendered on the server."""

from typing import final

from django.http import HttpRequest, HttpResponse
from django.views import View


@final
class LibraryPage(View):
    """Page that shows how far the queue of set-ups is."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the queue by table size and the CPU temperature."""
        return HttpResponse()

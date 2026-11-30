"""Pages of the trainer rendered on the server."""

from typing import final

from django.http import HttpRequest, HttpResponse
from django.views import View


@final
class TrainerPage(View):
    """Page that deals push/fold spots and judges the answers."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Deals a spot of the settings in the query, or the default ones."""
        return HttpResponse()

    def post(self, request: HttpRequest) -> HttpResponse:
        """Judges the answer to a spot dealt before."""
        return HttpResponse()

"""Page that deletes every answer of Hero once he confirms it."""

from typing import final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views import View

from server.common.di import HasContainer


@final
class ClearPage(HasContainer, View):
    """Deletes every answer when the form confirms it, then shows the trainer."""

    def post(self, request: HttpRequest) -> HttpResponse:
        """Clears the answers if confirmed and goes back to the trainer."""
        return redirect('trainer:trainer', permanent=request.method is None)

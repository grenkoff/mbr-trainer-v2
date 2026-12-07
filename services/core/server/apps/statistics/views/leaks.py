"""Page of where Hero loses chip EV at push/fold, by situation."""

from typing import final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.common.di import HasContainer


@final
class LeaksPage(HasContainer, View):
    """Page of Hero's push/fold next to the chip EV equilibrium and the opponents."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the report of the spots the filter of the query keeps."""
        return render(request, 'statistics/leaks.html', {})

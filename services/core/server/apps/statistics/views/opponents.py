"""Page of the average opponent against Hero and HRC."""

from typing import Final, final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.common.di import HasContainer

_TEMPLATE: Final = 'statistics/opponents.html'


@final
class OpponentsPage(HasContainer, View):
    """Page of how the opponents play preflop, against HRC and what they show."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the opponents of the tournaments in the filter of the query."""
        return render(request, _TEMPLATE)

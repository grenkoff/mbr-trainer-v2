"""Page of the average opponent against Hero and HRC."""

from typing import Final, final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.statistics.logic.usecases.show_opponents import ShowOpponents
from server.apps.statistics.views.pages import FilterForm
from server.apps.statistics.views.rivalry import Rivalry
from server.apps.statistics.views.sighting import SightForm
from server.common.di import HasContainer

_TEMPLATE: Final = 'statistics/opponents.html'


@final
class OpponentsPage(HasContainer, View):
    """Page of how the opponents play preflop, against HRC and what they show."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the opponents of the tournaments in the filter of the query."""
        opponents = self.resolve(ShowOpponents)(FilterForm(request.GET).chosen())
        form = FilterForm(request.GET, opponents.buyins)
        seeing = SightForm(request.GET)
        facts = Rivalry(opponents, seeing.sight()).facts()
        return render(request, _TEMPLATE, {'form': form, 'seeing': seeing, **facts})

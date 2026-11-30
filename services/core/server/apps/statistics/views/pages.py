"""Pages of the statistics rendered on the server."""

import datetime as dt
from collections.abc import Mapping, Sequence
from decimal import Decimal
from typing import Final, cast, final

from django import forms
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.statistics.logic.tournaments import Filter
from server.apps.statistics.logic.usecases.show_stats import ShowStats
from server.apps.statistics.views.report import Report
from server.common.di import HasContainer

_TEMPLATE: Final = 'statistics/stats.html'
_DAY: Final = forms.DateInput(attrs={'type': 'date', 'class': 'ds-input'})
_PICK: Final = forms.Select(attrs={'class': 'ds-input'})
_BUYIN: Final = 'buyin'


@final
class FilterForm(forms.Form):
    """Days and buy-in of the tournaments to sum up."""

    first = forms.DateField(label='С', required=False, widget=_DAY)
    last = forms.DateField(label='По', required=False, widget=_DAY)
    buyin = forms.TypedChoiceField(
        label='Бай-ин',
        required=False,
        coerce=Decimal,
        empty_value=None,
        widget=_PICK,
    )

    def __init__(self, query: Mapping[str, str], buyins: Sequence[Decimal]) -> None:
        """Takes the query and the buy-ins Hero played, to choose from."""
        super().__init__(query)
        picked = cast(forms.TypedChoiceField, self.fields[_BUYIN])
        offered = ((str(buyin), f'${buyin}') for buyin in buyins)
        picked.choices = [('', 'Любой'), *offered]

    def chosen(self) -> Filter:
        """Returns the filter of a valid form."""
        cleaned = self.cleaned_data
        buyin = cleaned[_BUYIN]
        return Filter(
            first=cleaned['first'] or dt.date.min,
            last=cleaned['last'] or dt.date.max,
            buyin=(buyin,) if buyin else (),
        )


@final
class StatsPage(HasContainer, View):
    """Page of Hero's results and preflop play over the tournaments filtered."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the stats of the tournaments in the filter of the query."""
        everything = self.resolve(ShowStats)(Filter())
        form = FilterForm(request.GET, everything.buyins)
        stats = (
            self.resolve(ShowStats)(form.chosen()) if form.is_valid() else everything
        )
        return render(request, _TEMPLATE, {'form': form, **Report(stats).facts()})

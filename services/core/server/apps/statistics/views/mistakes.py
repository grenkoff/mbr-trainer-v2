"""Pages of Hero's mistakes against HRC."""

from typing import Final, final

from django import forms
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.statistics.logic.mistakes import ANY, Query
from server.apps.statistics.logic.stages import POSITIONS
from server.apps.statistics.logic.usecases.show_mistakes import (
    ShowMistake,
    ShowMistakes,
)
from server.apps.statistics.views.errors import Errors, Shown
from server.apps.statistics.views.summary import Summary
from server.common.di import HasContainer

_PAGE: Final = 'page'
_COUNTS: Final = tuple(map(str, range(2, 10)))
_PLAYERS: Final = (('', 'Любое'), *zip(_COUNTS, _COUNTS, strict=True))
_KINDS: Final = (
    (ANY, 'Любое'),
    ('open', 'Пуш'),
    ('call', 'Колл пуша'),
    ('overcall', 'Оверколл'),
)
_SEATS: Final = ((ANY, 'Любая'), *zip(POSITIONS, POSITIONS, strict=True))


def _select() -> forms.Select:
    """Returns a dropdown in the style of the design system."""
    return forms.Select(attrs={'class': 'ds-input'})


@final
class MistakesForm(forms.Form):
    """Which decisions to list and in which order."""

    players = forms.TypedChoiceField(
        label='Игроков',
        required=False,
        coerce=int,
        empty_value=None,
        choices=_PLAYERS,
        widget=_select(),
    )
    kind = forms.ChoiceField(
        label='Решение',
        required=False,
        choices=_KINDS,
        widget=_select(),
    )
    position = forms.ChoiceField(
        label='Позиция',
        required=False,
        choices=_SEATS,
        widget=_select(),
    )
    every = forms.BooleanField(label='Все решения', required=False)
    newest = forms.BooleanField(label='Сначала новые', required=False)
    page = forms.IntegerField(required=False, min_value=1, widget=forms.HiddenInput)

    def query(self) -> Query:
        """Returns the query of a valid form."""
        cleaned = self.cleaned_data
        return Query(
            players=cleaned['players'] or 0,
            kind=cleaned['kind'] or ANY,
            position=cleaned['position'] or ANY,
            every=cleaned['every'],
            newest=cleaned['newest'],
            page=cleaned[_PAGE] or 1,
        )


@final
class MistakesPage(HasContainer, View):
    """Page of Hero's push/fold decisions against HRC, the mistakes by default."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders a page of the decisions of the query."""
        form = MistakesForm(request.GET)
        query = form.query() if form.is_valid() else Query()
        sheet = self.resolve(ShowMistakes)(query)
        kept = request.GET.copy()
        kept.pop(_PAGE, None)
        context = {
            'form': form,
            'kept': kept.urlencode(),
            **Errors(sheet).facts(),
            **Summary(sheet.verdicts).facts(),
        }
        return render(request, 'statistics/mistakes.html', context)


@final
class MistakePage(HasContainer, View):
    """Page of Hero's decision in one hand: both values, the loss, the range."""

    def get(self, request: HttpRequest, hand: str) -> HttpResponse:
        """Renders the decision of the hand, or raises 404 without one."""
        found = self.resolve(ShowMistake)(hand)
        if not found:
            raise Http404(hand)
        return render(request, 'statistics/mistake.html', Shown(found[0]).facts())

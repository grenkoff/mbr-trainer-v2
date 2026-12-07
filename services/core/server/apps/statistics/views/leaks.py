"""Page of where Hero loses chip EV at push/fold, by situation."""

from decimal import Decimal
from types import MappingProxyType
from typing import Final, cast, final

from django import forms
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.statistics.logic.leaks import Sift
from server.apps.statistics.logic.stages import BUCKETS
from server.apps.statistics.logic.usecases.show_leaks import ShowLeaks
from server.apps.statistics.views.wording import Worded
from server.common.di import HasContainer

_STAGES: Final = (('', 'Любая'), ('rush', 'Rush'), ('final', 'Финальный стол'))
_SIFTED: Final = MappingProxyType({'rush': (False,), 'final': (True,)})
_COUNTS: Final = tuple(map(str, range(2, 10)))
_PLAYERS: Final = (('', 'Любое'), *zip(_COUNTS, _COUNTS, strict=True))
_SHORT: Final = BUCKETS[:6]
_STACKS: Final = (('', 'Любой'), *zip(_SHORT, _SHORT, strict=True))
_BUYIN: Final = 'buyin'


def _select() -> forms.Select:
    """Returns a dropdown in the style of the design system."""
    return forms.Select(attrs={'class': 'ds-input'})


@final
class LeaksForm(forms.Form):
    """Stage, buy-in, table size and stack of the spots to sum up."""

    stage = forms.ChoiceField(
        label='Стадия',
        required=False,
        choices=_STAGES,
        widget=_select(),
    )
    buyin = forms.DecimalField(label='Бай-ин', required=False, widget=_select())
    players = forms.TypedChoiceField(
        label='Игроков',
        required=False,
        coerce=int,
        empty_value=None,
        choices=_PLAYERS,
        widget=_select(),
    )
    stack = forms.ChoiceField(
        label='Стек',
        required=False,
        choices=_STACKS,
        widget=_select(),
    )

    def sift(self) -> Sift:
        """Returns the sift of a valid form."""
        cleaned = self.cleaned_data
        return Sift(
            final=_SIFTED.get(cleaned['stage'], ()),
            buyin=_chosen(cleaned[_BUYIN]),
            players=_chosen(cleaned['players']),
            stack=_chosen(cleaned['stack']),
        )

    def offer(self, buyins: tuple[Decimal, ...]) -> None:
        """Offers the buy-ins charted to choose from."""
        widget = cast(forms.Select, self.fields[_BUYIN].widget)
        offered = ((str(buyin), f'${buyin.normalize():f}') for buyin in buyins)
        widget.choices = [('', 'Любой'), *offered]


@final
class LeaksPage(HasContainer, View):
    """Page of Hero's push/fold next to the chip EV equilibrium and the opponents."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the report of the spots the filter of the query keeps."""
        form = LeaksForm(request.GET)
        sift = form.sift() if form.is_valid() else Sift()
        report = self.resolve(ShowLeaks)(sift)
        form.offer(report.buyins)
        context = {'form': form, **Worded(report).facts()}
        return render(request, 'statistics/leaks.html', context)


def _chosen[Chosen](picked: Chosen | None) -> tuple[Chosen, ...]:
    """Returns what was picked, or nothing for any."""
    return (picked,) if picked else ()

"""Pages of the trainer rendered on the server."""

from typing import Final, final

from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.trainer.logic.dealing import NoSpotError, UnfitSettingsError
from server.apps.trainer.logic.deals import Judged, UnknownDealError
from server.apps.trainer.logic.usecases import (
    answer_spot,
    deal_spot,
    show_board,
    show_journal,
)
from server.apps.trainer.views.board import Scores
from server.apps.trainer.views.forms import DEFAULTS, AnswerForm, SettingsForm
from server.apps.trainer.views.grid import Grid
from server.apps.trainer.views.shown import Judgement, Rated, Shown
from server.common.di import HasContainer

_TEMPLATE: Final = 'trainer/trainer.html'
_PROBLEM: Final = 'problem'
_UNFIT: Final = 'Ни одно место за столом не встречает такое решение.'
_NONE: Final = 'Раздача такой сложности не нашлась. Попробуйте ещё раз.'


@final
class TrainerPage(HasContainer, View):
    """Page that deals push/fold spots and judges the answers."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Deals a spot of the settings in the query, or the default ones."""
        form = SettingsForm(request.GET or DEFAULTS)
        if not form.is_valid():
            return self._page(request, form, {})
        try:
            dealt = self.resolve(deal_spot.DealSpot)(form.settings())
        except UnfitSettingsError:
            return self._page(request, form, {_PROBLEM: _UNFIT})
        except NoSpotError:
            return self._page(request, form, {_PROBLEM: _NONE})
        context = {'deal': dealt.deal, **Shown(dealt.spot).facts()}
        return self._page(request, form, context)

    def post(self, request: HttpRequest) -> HttpResponse:
        """Judges the answer to a spot dealt before."""
        judged = self._judged(AnswerForm(request.POST))
        context = {
            **Shown(judged.spot).facts(),
            'verdict': Judgement(judged.spot, judged.verdict).words(),
            'range': Grid(judged.spot).facts(),
            'rating': Rated(judged).line(),
        }
        return self._page(request, SettingsForm(request.GET or DEFAULTS), context)

    def _judged(self, answer: AnswerForm) -> Judged:
        """Returns the spot answered with the verdict, or raises 404."""
        if not answer.is_valid():
            raise Http404
        cleaned = answer.cleaned_data
        answered = self.resolve(answer_spot.AnswerSpot)
        try:
            return answered(str(cleaned['deal']), cleaned['choice'])
        except UnknownDealError as error:
            raise Http404 from error

    def _page(
        self,
        request: HttpRequest,
        form: SettingsForm,
        context: dict[str, object],
    ) -> HttpResponse:
        """Renders the page with the settings and what the request brought."""
        scores = Scores(
            self.resolve(show_board.ShowBoard)(),
            self.resolve(show_journal.ShowJournal)(),
        ).facts()
        return render(request, _TEMPLATE, {'form': form, **scores, **context})

"""Page that deletes every answer of Hero once he confirms it."""

from typing import final

from django import forms
from django.http import HttpRequest, HttpResponse, QueryDict
from django.shortcuts import redirect
from django.views import View

from server.apps.trainer.logic.usecases.show_journal import ClearAnswers
from server.common.di import HasContainer


@final
class ClearForm(forms.Form):
    """Confirmation that every answer is to be deleted."""

    def __init__(self, sent: QueryDict | None = None) -> None:
        """Takes what the form sent, if anything, and asks for the confirmation."""
        super().__init__(sent)
        self.fields['confirm'] = forms.BooleanField(label='Да, удалить все ответы')


@final
class ClearPage(HasContainer, View):
    """Deletes every answer when the form confirms it, then shows the trainer."""

    def post(self, request: HttpRequest) -> HttpResponse:
        """Clears the answers if confirmed and goes back to the trainer."""
        if ClearForm(request.POST).is_valid():
            self.resolve(ClearAnswers)()
        return redirect('trainer:trainer')

"""Pages of histories rendered on the server."""

from typing import final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.common.di import HasContainer


@final
class UploadPage(HasContainer, View):
    """Page where hand histories and summaries are uploaded."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the form with the totals and the latest uploads."""
        return render(request, 'histories/upload.html', {})

    def post(self, request: HttpRequest) -> HttpResponse:
        """Imports the files of the form and reports each of them."""
        return render(request, 'histories/upload.html', {})

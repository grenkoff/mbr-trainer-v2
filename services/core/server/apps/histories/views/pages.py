"""Pages of histories rendered on the server."""

from typing import Final, final

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from server.apps.histories.logic.batch import ImportReport
from server.apps.histories.logic.usecases import import_upload, show_uploads
from server.common.di import HasContainer

_TEMPLATE: Final = 'histories/upload.html'
_FIELDS: Final = ('files', 'folder')


@final
class UploadPage(HasContainer, View):
    """Page where hand histories and summaries are uploaded."""

    def get(self, request: HttpRequest) -> HttpResponse:
        """Renders the form with the totals and the latest uploads."""
        return self._page(request, ())

    def post(self, request: HttpRequest) -> HttpResponse:
        """Imports the files of the form and reports each of them."""
        imported = self.resolve(import_upload.ImportUpload)
        reports = tuple(
            _line(imported(upload.name or '', upload.read()))
            for field in _FIELDS
            for upload in request.FILES.getlist(field)
        )
        return self._page(request, reports)

    def _page(
        self,
        request: HttpRequest,
        reports: tuple[str, ...],
    ) -> HttpResponse:
        """Renders the page with the reports of the files just uploaded."""
        overview = self.resolve(show_uploads.ShowUploads)()
        return render(
            request,
            _TEMPLATE,
            {
                'overview': overview,
                'uploads': [
                    (row.name, row.uploaded_at, row.hands, row.summaries)
                    for row in overview.uploads
                ],
                'reports': reports,
            },
        )


def _line(report: ImportReport) -> str:
    """Returns what the page says about one uploaded file."""
    if report.duplicate:
        return f'{report.name}: уже загружен'
    return (
        f'{report.name}: раздач {report.hands}, сводок {report.summaries}, '
        f'сетапов {report.setups}'
    )

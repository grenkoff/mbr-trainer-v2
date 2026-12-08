"""Tests of the summaries of tournaments kept in the database."""

import io
import zipfile

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from server.apps.histories import models
from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import SUMMARY

pytestmark = pytest.mark.django_db


def _zipped(*summaries: str) -> bytes:
    """Returns a zip archive with one file per summary."""
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, 'w') as packed:
        for index, summary in enumerate(summaries):
            packed.writestr(f'summary-{index}.txt', summary)
    return archive.getvalue()


def _queries(*numbers: str) -> int:
    """Returns how many queries an upload of summaries of the tournaments costs."""
    upload = _zipped(*(SUMMARY.replace('200000001', number) for number in numbers))
    captured = CaptureQueriesContext(connection)
    with captured:
        ImportUpload(StoredHistories(StoredOutbox()))('summaries.zip', upload)
    return len(captured.captured_queries)


def test_many_summaries_cost_as_much_as_one() -> None:
    single = _queries('300000001')

    many = _queries('300000002', '300000003', '300000004')

    assert many == single


def test_first_summary_of_a_tournament_wins() -> None:
    upload = _zipped(SUMMARY, SUMMARY.replace('2nd', '3rd'))

    report = ImportUpload(StoredHistories(StoredOutbox()))('both.zip', upload)

    assert report.summaries == 1
    assert models.Summary.objects.get().place == 2

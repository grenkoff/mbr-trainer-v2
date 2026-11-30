"""Tests of the results adjusted for all-ins on the page of the statistics."""

from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.statistics.infra.swings import StoredSwings
from server.apps.statistics.logic.adjusted import Swings
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import HISTORY_FILE

_SWUNG: Final = Swings(-1000, 500, 0.25, 1.75, 1.25, 0.5)


@pytest.fixture
def swung(db: None) -> None:
    """Uploads the hands of a tournament and keeps its swings."""
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())
    StoredSwings().keep('200000001', _SWUNG)


@pytest.mark.usefixtures('swung')
def test_stats_page_shows_all_in_results(client: Client) -> None:
    response = client.get(reverse('statistics:stats'))

    page = ' '.join(response.content.decode().split())
    assert 'Фишки Rush, олл-ин EV</dt>' in page
    assert '+500' in page
    assert '+1.75' in page

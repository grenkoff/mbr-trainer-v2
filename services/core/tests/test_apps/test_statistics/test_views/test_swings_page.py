"""Tests of the results adjusted for all-ins on the page of the statistics."""

from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.statistics.infra.swings import StoredSwings
from server.apps.statistics.logic.swings import Swings
from tests.test_apps.test_statistics.solved import summed_up, upload_finished

_SWUNG: Final = Swings(-1000, 500, 0.25, 1.75, 1.25, 0.5)


@pytest.fixture
def swung(db: None) -> None:
    """Uploads a tournament, sums it up and keeps its swings."""
    upload_finished()
    summed_up()
    StoredSwings().keep('200000001', _SWUNG)


@pytest.mark.usefixtures('swung')
def test_stats_page_shows_all_in_results(client: Client) -> None:
    response = client.get(reverse('statistics:stats'))

    page = ' '.join(response.content.decode().split())
    assert 'ROI без удачи</th>' in page
    assert '<td>-1,000 / +500</td>' in page
    assert '<td>+0.25 / +1.75</td>' in page
    assert '<td>+1.25 / +0.50</td>' in page

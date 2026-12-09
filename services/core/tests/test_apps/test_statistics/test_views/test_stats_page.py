"""Tests of the page of the statistics, added up from the tournaments summed up."""

from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from tests.test_apps.test_statistics.solved import summed_up, upload_finished

_UPLOADED: Final = 'uploaded'
_SUMMED: Final = 'summed'
_PAGE: Final = reverse('statistics:stats')
_TILE: Final = '<dt class="ds-muted">Турниров</dt> <dd class="font-heading text-xl'


@pytest.fixture
def uploaded(db: None) -> None:
    """Uploads the hands and the summary of a tournament."""
    upload_finished()


@pytest.fixture
def summed(db: None) -> None:
    """Uploads the hands and the summary of a tournament and sums it up."""
    upload_finished()
    summed_up()


@pytest.mark.usefixtures(_SUMMED)
def test_stats_page_shows_results_and_preflop(client: Client) -> None:
    response = client.get(_PAGE)

    assert response.status_code == HTTPStatus.OK
    page = ' '.join(response.content.decode().split())
    assert f'{_TILE} font-semibold">1</dd>' in page
    assert 'Префлоп: Финальный стол' in page
    assert '<td>BTN</td> <td>1</td>' in page


@pytest.mark.usefixtures(_SUMMED)
def test_stats_page_charts_the_results(client: Client) -> None:
    page = client.get(_PAGE).content.decode()

    assert 'Результат, BI нарастающим итогом' in page
    assert page.count('<polyline') == 6


@pytest.mark.usefixtures(_SUMMED)
def test_stats_page_filters_by_dates_and_buyin(client: Client) -> None:
    before = client.get(_PAGE, {'last': '2026-10-17'}).content.decode()
    dear = client.get(_PAGE, {'buyin': '25.00'}).content.decode()

    assert 'Раздач нет' in before
    assert 'нарастающим итогом' not in before
    assert 'Префлоп: Rush' in dear


@pytest.mark.usefixtures(_UPLOADED)
def test_stats_wait_for_the_sums(client: Client) -> None:
    page = client.get(_PAGE).content.decode()

    assert 'Раздач нет' in page

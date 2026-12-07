"""Tests of the page that shows where Hero loses chip EV."""

from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.statistics.infra.charts import StoredCharts
from server.apps.statistics.logic.charting import Charted
from server.apps.statistics.models import Chart
from tests.test_apps.test_statistics.charted import CALLED, PLAN, deal

_PAGE: Final = reverse('statistics:leaks')


def _page(client: Client, query: str = '') -> str:
    """Returns the page of the query with its whitespace squeezed."""
    response = client.get(f'{_PAGE}{query}')
    assert response.status_code == HTTPStatus.OK
    return ' '.join(response.content.decode().split())


@pytest.fixture
def charted(db: None) -> None:
    """Keeps the spots of a shove of v1 that Hero folds to and v2 calls."""
    StoredCharts().keep('200000001', Charted(deal(*CALLED), (PLAN,)).spots())


@pytest.mark.usefixtures('charted')
def test_situation_puts_hero_next_to_the_equilibrium(client: Client) -> None:
    page = _page(client)

    assert '<td>Колл пуша</td> <td>BTN</td> <td>1</td> <td>0%</td> <td>50%</td>' in page
    assert '<td>AKs</td>' in page
    assert 'Потеряно ChipEV: 0.30 bb' in page


@pytest.mark.usefixtures('charted')
def test_breakdowns_word_the_groups(client: Client) -> None:
    page = _page(client)

    assert '<td>Финальный стол</td>' in page
    assert '<td>$25</td>' in page
    assert '<td>8-12bb</td>' in page


@pytest.mark.usefixtures('charted')
def test_filter_keeps_only_the_spots_asked(client: Client) -> None:
    page = _page(client, '?stage=rush')

    assert '<td>AKs</td>' not in page
    assert 'Решений пуш/фолда пока нет' in page


@pytest.mark.django_db
def test_page_tells_how_many_tournaments_wait(client: Client) -> None:
    Chart.objects.create(tournament='200000001')

    assert 'Ждут разбора турниров: 1' in _page(client)


@pytest.mark.usefixtures('charted')
def test_invalid_filter_shows_every_spot(client: Client) -> None:
    assert '<td>AKs</td>' in _page(client, '?buyin=3')

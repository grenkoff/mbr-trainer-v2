"""Tests of the page that shows how far the queue of set-ups is."""

from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.library.models import SolveJob
from tests.test_apps.test_library.setups import queued

_PAGE: Final = reverse('library:library')
_HEADS_UP: Final = (9000, 6000)


def _page(client: Client) -> str:
    """Returns the page with its whitespace collapsed."""
    response = client.get(_PAGE)
    assert response.status_code == HTTPStatus.OK
    return ' '.join(response.content.decode().split())


@pytest.mark.django_db
def test_page_shows_the_time_left_of_the_queue(client: Client) -> None:
    job = queued('BR2', _HEADS_UP)
    SolveJob.objects.filter(pk=job.pk).update(status='done', seconds=90)
    queued('BR3', _HEADS_UP)

    page = _page(client)

    assert 'В очереди' in page
    assert '≈ 2 мин' in page


@pytest.mark.django_db
def test_page_says_when_nothing_is_queued(client: Client) -> None:
    assert 'Сетапов в очереди нет' in _page(client)

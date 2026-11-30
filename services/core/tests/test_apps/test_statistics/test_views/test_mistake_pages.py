"""Tests of the decisions read from histories and library and their pages."""

from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.library.infra.queue import StoredQueue
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.library.logic.queue import Solved
from server.apps.statistics.infra.decisions import ScoredDecisions
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import HISTORY_FILE
from tests.test_apps.test_library.setups import queued

_HAND: Final = 'BR1000000001'
_CLASSES: Final = range(169)


@pytest.fixture
def solved(db: None) -> None:
    """Uploads the hands of a tournament and solves its final-table shove."""
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())
    queued(_HAND, (12500, 18000, 9350, 6150))
    queue = StoredQueue(StoredOutbox())
    plays = tuple(0.5 for _ in _CLASSES)
    gains = tuple(3.0 for _ in _CLASSES)
    queue.finish(queue.claim()[0], Solved((0, 1, 2, 3), ((1,),), (plays,), (gains,), (2.9,)))


@pytest.mark.usefixtures('solved')
def test_hero_shove_is_scored_through_both_facades() -> None:
    scored = ScoredDecisions(StoredTournaments(), StoredSolutions()).scored()

    shove = scored[0]
    assert (shove.hand, shove.position, shove.kind) == (_HAND, 'BTN', 'open')
    assert shove.depth == pytest.approx(9350 / 1200)
    assert (shove.label(), shove.loss()) == ('AKo', 0)


@pytest.mark.usefixtures('solved')
def test_mistakes_page_lists_the_decisions(client: Client) -> None:
    mistakes = client.get(reverse('statistics:mistakes')).content.decode()
    every = client.get(reverse('statistics:mistakes'), {'every': 'on'}).content.decode()

    assert 'Ошибок нет' in mistakes
    assert _HAND in every
    assert 'Ah Kd' in every


@pytest.mark.usefixtures('solved')
def test_mistake_page_shows_values_and_range(client: Client) -> None:
    response = client.get(reverse('statistics:mistake', args=[_HAND]))

    page = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert 'Диапазон HRC — 50.0%' in page
    assert page.count('aria-current="true"') == 1


@pytest.mark.django_db
def test_hand_without_a_decision_is_not_found(client: Client) -> None:
    response = client.get(reverse('statistics:mistake', args=['BR9']))

    assert response.status_code == HTTPStatus.NOT_FOUND

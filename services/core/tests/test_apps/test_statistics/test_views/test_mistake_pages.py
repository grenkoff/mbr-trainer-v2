"""Tests of the decisions read from histories and library and their pages."""

from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.statistics.infra.decisions import ScoredDecisions
from tests.test_apps.test_statistics.solved import HAND, solve_shove

_LIST: Final = reverse('statistics:mistakes')


@pytest.fixture
def solved(db: None) -> None:
    """Uploads the hands of a tournament and solves its final-table shove."""
    solve_shove()


@pytest.mark.usefixtures('solved')
def test_hero_shove_is_scored_through_facades() -> None:
    scored = ScoredDecisions(StoredTournaments(), StoredSolutions()).scored()

    shove = scored[0]
    assert (shove.hand, shove.position, shove.kind) == (HAND, 'BTN', 'open')
    assert shove.depth == pytest.approx(9350 / 1200)
    assert (shove.label(), shove.loss()) == ('AKo', 0)


@pytest.mark.usefixtures('solved')
def test_mistakes_page_lists_the_decisions(client: Client) -> None:
    mistakes = client.get(_LIST).content.decode()
    every = client.get(_LIST, {'every': 'on'}).content.decode()

    assert 'Ошибок нет' in mistakes
    assert 'На решение, mBI' in mistakes
    assert HAND in every
    assert 'Ah Kd' in every


@pytest.mark.usefixtures('solved')
def test_mistake_page_shows_values_and_range(client: Client) -> None:
    response = client.get(reverse('statistics:mistake', args=[HAND]))

    page = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert 'Диапазон HRC — 50.0%' in page
    assert page.count('aria-current="true"') == 1


@pytest.mark.django_db
def test_hand_without_a_decision_is_not_found(client: Client) -> None:
    response = client.get(reverse('statistics:mistake', args=['BR9']))

    assert response.status_code == HTTPStatus.NOT_FOUND

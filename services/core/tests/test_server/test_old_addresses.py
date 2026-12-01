"""Tests of the addresses of the old one-page site."""

from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
def test_old_home_page_moves_to_the_trainer(client: Client) -> None:
    response = client.get('/index.html')

    assert response.status_code == HTTPStatus.MOVED_PERMANENTLY
    assert response['Location'] == '/'

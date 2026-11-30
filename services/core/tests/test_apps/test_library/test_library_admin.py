"""Tests of the admin panel of library."""

from http import HTTPStatus

import pytest
from django.test import Client

from tests.test_apps.test_library.setups import queued


@pytest.mark.django_db
def test_admin_lists_the_queue(admin_client: Client) -> None:
    queued('BR2', (9000, 6000))

    response = admin_client.get('/admin/library/solvejob/')

    assert response.status_code == HTTPStatus.OK
    assert 'hrc-nooc' in response.content.decode()

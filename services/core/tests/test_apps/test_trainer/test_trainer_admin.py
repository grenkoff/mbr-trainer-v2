"""Tests of the admin panel of the trainer."""

from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
def test_admin_lists_the_deals(admin_client: Client) -> None:
    response = admin_client.get('/admin/trainer/deal/')

    assert response.status_code == HTTPStatus.OK

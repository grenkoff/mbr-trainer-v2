"""Tests of the layout every page of the site shares."""

from http import HTTPStatus
from typing import Final

import pytest
from django.conf import LazySettings
from django.test import Client
from django.urls import reverse

_UPLOAD_LINK: Final = f'href="{reverse("histories:upload")}"'


@pytest.mark.django_db
@pytest.mark.parametrize('page', ['histories:upload'])
def test_pages_show_the_site_navigation(client: Client, page: str) -> None:
    response = client.get(reverse(page))

    header = response.content.decode().partition('</header>')[0]
    assert _UPLOAD_LINK in header


@pytest.mark.django_db
def test_design_page_has_no_module_links(client: Client) -> None:
    response = client.get(reverse('design'))

    assert response.status_code == HTTPStatus.OK
    assert _UPLOAD_LINK not in response.content.decode()


@pytest.mark.django_db
@pytest.mark.parametrize(
    'fragment',
    [
        '<html lang="en"',
        'name="viewport"',
        '/static/site/site.css',
        '<header',
        '<main',
    ],
)
def test_pages_share_one_layout(client: Client, fragment: str) -> None:
    response = client.get(reverse('histories:upload'))

    assert fragment in response.content.decode()


@pytest.mark.django_db
def test_layout_names_the_site(client: Client, settings: LazySettings) -> None:
    settings.SITE_NAME = 'Tea house'

    response = client.get(reverse('histories:upload'))

    footer = response.content.decode().partition('<footer')[2]
    assert 'Tea house' in footer

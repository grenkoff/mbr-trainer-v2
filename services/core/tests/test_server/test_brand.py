"""Tests of the language, the theme and the name the pages carry."""

import pytest
from django.test import Client
from django.urls import reverse


def _page(client: Client) -> str:
    """Returns the upload page as a visitor gets it."""
    return client.get(reverse('histories:upload')).content.decode()


@pytest.mark.django_db
def test_pages_are_russian_in_the_bold_theme(client: Client) -> None:
    assert '<html lang="ru" data-theme="bold">' in _page(client)


@pytest.mark.django_db
def test_pages_carry_the_name_of_the_site(client: Client) -> None:
    assert 'Mystery Battle Royale' in _page(client)


@pytest.mark.django_db
def test_staff_choose_the_theme_in_russian(admin_client: Client) -> None:
    page = ' '.join(_page(admin_client).split())

    assert '<span>Тема</span>' in page
    assert 'Применить' in page

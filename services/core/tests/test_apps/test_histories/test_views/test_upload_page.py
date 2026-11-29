"""Tests of the page where hand histories are uploaded."""

from http import HTTPStatus
from typing import Final

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from tests.test_apps.test_histories.samples import HISTORY_FILE, SUMMARY

_PAGE: Final = reverse('histories:upload')


def _sent(name: str, text: str) -> SimpleUploadedFile:
    """Returns a file as a browser sends it."""
    return SimpleUploadedFile(name, text.encode(), content_type='text/plain')


@pytest.mark.django_db
def test_page_takes_files_and_a_folder(client: Client) -> None:
    response = client.get(_PAGE)

    assert response.status_code == HTTPStatus.OK
    page = ' '.join(response.content.decode().split())
    assert 'enctype="multipart/form-data"' in page
    assert 'name="files" multiple' in page
    assert 'name="folder" multiple webkitdirectory' in page


@pytest.mark.django_db
def test_upload_reports_every_file(client: Client) -> None:
    response = client.post(
        _PAGE,
        {
            'files': [_sent('hands.txt', HISTORY_FILE), _sent('t.txt', SUMMARY)],
            'folder': [_sent('again.txt', HISTORY_FILE)],
        },
    )

    assert response.status_code == HTTPStatus.OK
    page = response.content.decode()
    assert 'hands.txt: раздач 3, сводок 0, сетапов 2' in page
    assert 't.txt: раздач 0, сводок 1, сетапов 0' in page
    assert 'again.txt: уже загружен' in page


@pytest.mark.django_db
def test_page_shows_totals_and_latest_uploads(client: Client) -> None:
    client.post(_PAGE, {'files': [_sent('hands.txt', HISTORY_FILE)]})

    page = client.get(_PAGE).content.decode()

    assert 'Турниров: 1' in page
    assert 'Раздач: 3' in page
    assert 'Сетапов финального стола: 2' in page
    assert '<td>hands.txt</td>' in page

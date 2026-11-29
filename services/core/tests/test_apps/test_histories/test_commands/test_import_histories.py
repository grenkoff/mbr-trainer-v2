"""Tests of the command that imports hand histories from files and folders."""

import io
from pathlib import Path

import pytest
from django.core.management import call_command

from server.apps.histories.models import Hand
from tests.test_apps.test_histories.samples import HISTORY_FILE, SUMMARY


def _imported(*paths: Path) -> str:
    """Runs the command on the paths and returns what it printed."""
    printed = io.StringIO()
    call_command('import_histories', *map(str, paths), stdout=printed)
    return printed.getvalue()


@pytest.mark.django_db
def test_command_imports_folders_and_files(tmp_path: Path) -> None:
    deep = tmp_path / 'week' / 'deep'
    deep.mkdir(parents=True)
    (deep / 'hands.txt').write_text(HISTORY_FILE)
    (tmp_path / 'summary.txt').write_text(SUMMARY)

    printed = _imported(tmp_path / 'week', tmp_path / 'summary.txt')

    assert 'deep/hands.txt: раздач 3, сводок 0, сетапов 2' in printed
    assert 'summary.txt: раздач 0, сводок 1, сетапов 0' in printed


@pytest.mark.django_db
def test_second_run_changes_nothing(tmp_path: Path) -> None:
    (tmp_path / 'hands.txt').write_text(HISTORY_FILE)
    _imported(tmp_path)

    printed = _imported(tmp_path)

    assert 'hands.txt: уже загружен' in printed
    assert Hand.objects.count() == 3

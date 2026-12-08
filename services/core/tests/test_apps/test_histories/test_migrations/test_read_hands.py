"""Tests of the migration that reads the hands uploaded before it."""

import datetime as dt
from typing import Final

import msgspec
import pytest
from django_test_migrations.migrator import Migrator

from server.apps.histories.logic.hand_text import HandText
from tests.test_apps.test_histories.samples import RUSH

_APP: Final = 'histories'


@pytest.mark.django_db
def test_migration_reads_hands_uploaded_before(migrator: Migrator) -> None:
    old = migrator.apply_initial_migration((_APP, '0002_hand_parsed'))
    tournaments = old.apps.get_model(_APP, 'Tournament')
    old.apps.get_model(_APP, 'Hand').objects.create(
        number='RC1000000004',
        tournament=tournaments.objects.create(number='200000001'),
        played_at=dt.datetime(2026, 10, 18, tzinfo=dt.UTC),
        final_stage=False,
        raw=RUSH,
    )

    new = migrator.apply_tested_migration((_APP, '0003_read_hands'))

    parsed = new.apps.get_model(_APP, 'Hand').objects.get().parsed
    read = msgspec.msgpack.encode(HandText(RUSH).hand())
    assert bytes(parsed or b'') == read

"""Tests of the migration that queues the tournaments uploaded before it."""

from typing import Final

import pytest
from django_test_migrations.migrator import Migrator

_APP: Final = 'statistics'


@pytest.mark.django_db
def test_tournaments_uploaded_before_are_queued(migrator: Migrator) -> None:
    old = migrator.apply_initial_migration((_APP, '0006_digests'))
    old.apps.get_model(_APP, 'Chart').objects.create(tournament='200000001')

    new = migrator.apply_tested_migration((_APP, '0007_queue_digests'))

    digests = new.apps.get_model(_APP, 'Digest').objects
    assert list(digests.values_list('tournament', 'stale')) == [('200000001', True)]

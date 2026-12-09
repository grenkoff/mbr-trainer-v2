"""Tests of the migration that queues the tournaments summed up to sum them again."""

from typing import Final

import pytest
from django_test_migrations.migrator import Migrator

_APP: Final = 'statistics'


@pytest.mark.django_db
def test_tournaments_summed_up_wait_again(migrator: Migrator) -> None:
    old = migrator.apply_initial_migration((_APP, '0007_queue_digests'))
    kept = old.apps.get_model(_APP, 'Digest').objects
    kept.create(tournament='200000001', stale=False, version=3)

    new = migrator.apply_tested_migration((_APP, '0008_requeue_digests'))

    digests = new.apps.get_model(_APP, 'Digest').objects
    assert list(digests.values_list('stale', 'version')) == [(True, 4)]

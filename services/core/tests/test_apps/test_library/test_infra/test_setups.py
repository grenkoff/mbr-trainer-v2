"""Tests of the set-ups library copies from the facts of histories."""

import pytest

from server.apps.library.infra.setups import QueuedSetups
from server.apps.library.models import Setup as KeptSetup
from server.apps.library.models import SolveJob
from tests.test_apps.uploads import imported


@pytest.mark.django_db
def test_set_ups_of_an_upload_are_kept_and_queued() -> None:
    QueuedSetups().receive(imported('BR1', 'BR2'))

    kept = KeptSetup.objects.filter(hand='BR2').values_list(
        'players',
        'stacks',
        'forced',
    )
    assert list(kept) == [(3, [12000, 8000, 7000], False)]
    assert set(SolveJob.objects.values_list('variant', 'status')) == {
        ('hrc-nooc', 'queued'),
        ('hrc', 'queued'),
    }
    assert SolveJob.objects.count() == 4


@pytest.mark.django_db
def test_set_ups_of_more_than_five_players_are_queued_without_overcalls() -> None:
    stacks = (9000, 8000, 7000, 6000, 5000, 4000)

    QueuedSetups().receive(imported('BR1', stacks=stacks))

    assert list(SolveJob.objects.values_list('variant', flat=True)) == ['hrc-nooc']


@pytest.mark.django_db
def test_the_same_set_ups_again_change_nothing() -> None:
    QueuedSetups().receive(imported('BR1'))

    QueuedSetups().receive(imported('BR1'))

    assert (KeptSetup.objects.count(), SolveJob.objects.count()) == (1, 2)

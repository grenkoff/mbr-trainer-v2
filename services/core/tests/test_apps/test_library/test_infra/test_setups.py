"""Tests of the set-ups library copies from the facts of histories."""

from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.public.events import HistoriesImported
from server.apps.histories.public.setups import Setup
from server.apps.library.infra.setups import QueuedSetups
from server.apps.library.models import SolveJob
from server.apps.library.models import Setup as KeptSetup
from server.common.outbox.relay import Envelope


def _envelope(*hands: str) -> Envelope:
    """Returns the fact of an upload that brought set-ups of the hands."""
    fact = HistoriesImported(
        id=uuid7(),
        tournaments=('200000001',),
        setups=tuple(
            Setup(
                hand=hand,
                tournament='200000001',
                level=10,
                small_blind=600,
                big_blind=1200,
                ante=150,
                stacks=(12000, 8000, 7000),
                forced=False,
            )
            for hand in hands
        ),
    )
    return Envelope(fact.id, msgspec.to_builtins(fact))


@pytest.mark.django_db
def test_set_ups_of_an_upload_are_kept_and_queued() -> None:
    QueuedSetups().receive(_envelope('BR1', 'BR2'))

    kept = KeptSetup.objects.filter(hand='BR2').values_list(
        'players',
        'stacks',
        'forced',
    )
    assert list(kept) == [(3, [12000, 8000, 7000], False)]
    assert set(SolveJob.objects.values_list('variant', 'status')) == {
        ('hrc-nooc', 'queued'),
    }
    assert SolveJob.objects.count() == 2


@pytest.mark.django_db
def test_the_same_set_ups_again_change_nothing() -> None:
    QueuedSetups().receive(_envelope('BR1'))

    QueuedSetups().receive(_envelope('BR1'))

    assert (KeptSetup.objects.count(), SolveJob.objects.count()) == (1, 1)

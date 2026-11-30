"""Tests of the command that relays events from the outbox."""

from typing import final
from uuid import UUID, uuid7

import msgspec
import pytest
from django.core.management import call_command

from server.common.outbox.models import Event
from server.common.outbox.outbox import StoredOutbox
from tests.signals import Terminating


@final
class _Fact(msgspec.Struct, frozen=True):
    """Fact of a topic nobody subscribes to."""

    id: UUID


@pytest.mark.django_db
def test_relay_events_drains_outbox_on_sigterm() -> None:
    StoredOutbox().add('tests.v1.unheard', _Fact(id=uuid7()))

    call_command('relay_events', stdout=Terminating())

    assert not Event.objects.exists()

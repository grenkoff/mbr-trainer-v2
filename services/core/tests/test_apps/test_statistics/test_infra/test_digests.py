"""Tests of the tournaments summed up and kept for the pages of the statistics."""

from typing import Final
from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.public.events import HistoriesImported
from server.apps.statistics.infra.digests import StaleDigests, StoredDigests
from server.common.outbox.relay import Envelope
from tests.test_apps.test_statistics.scouted import DIGEST

_TOURNAMENT: Final = '200000001'


def _imported() -> None:
    """Tells the digests that the tournament was uploaded."""
    fact = HistoriesImported(id=uuid7(), tournaments=(_TOURNAMENT,), setups=())
    StaleDigests().receive(Envelope(fact.id, msgspec.to_builtins(fact)))


@pytest.mark.django_db
def test_uploaded_tournament_waits_until_kept() -> None:
    _imported()
    waiting = StoredDigests().stale()
    StoredDigests().keep(waiting[0], DIGEST)

    assert [one.tournament for one in waiting] == [_TOURNAMENT]
    assert StoredDigests().stale() == ()
    assert StoredDigests().scouted() == DIGEST.scouted
    assert StoredDigests().scored() == DIGEST.decisions

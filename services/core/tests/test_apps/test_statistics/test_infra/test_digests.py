"""Tests of the tournaments summed up and kept for the pages of the statistics."""

from typing import Final
from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.public.events import HistoriesImported
from server.apps.library.public.events import SetupSolved
from server.apps.statistics import models
from server.apps.statistics.infra.digests import (
    SolvedDigests,
    StaleDigests,
    StoredDigests,
)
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


@pytest.mark.django_db
def test_solved_hand_makes_the_tournament_wait() -> None:
    _imported()
    waiting = StoredDigests().stale()
    fact = SetupSolved(id=uuid7(), hand='BR1', tournament=_TOURNAMENT, variant='v')
    SolvedDigests().receive(Envelope(fact.id, msgspec.to_builtins(fact)))
    StoredDigests().keep(waiting[0], DIGEST)

    assert [one.version for one in StoredDigests().stale()] == [2]
    assert StoredDigests().scored() == DIGEST.decisions


@pytest.mark.django_db
def test_sums_of_an_older_layout_wait_again() -> None:
    models.Digest.objects.create(tournament=_TOURNAMENT, stale=False, layout=1)

    assert [one.tournament for one in StoredDigests().stale()] == [_TOURNAMENT]


@pytest.mark.django_db
def test_sums_of_the_current_layout_do_not_wait() -> None:
    models.Digest.objects.create(tournament=_TOURNAMENT, stale=False, layout=2)

    assert StoredDigests().stale() == ()

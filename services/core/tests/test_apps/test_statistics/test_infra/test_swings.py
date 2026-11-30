"""Tests of the swings of the tournaments kept by statistics."""

from typing import Final
from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.public.events import HistoriesImported
from server.apps.statistics.infra.swings import StaleSwings, StoredSwings
from server.apps.statistics.logic.adjusted import Swings
from server.apps.statistics.models import Swing
from server.common.outbox.relay import Envelope

_TOURNAMENT: Final = '200000001'
_SWUNG: Final = Swings(-1000, 500, 0, 1.75, 1.25, 0.5)


def _imported() -> None:
    """Delivers the fact of an upload of hands of the tournament."""
    fact = HistoriesImported(id=uuid7(), tournaments=(_TOURNAMENT,), setups=())
    StaleSwings().receive(Envelope(fact.id, msgspec.to_builtins(fact)))


@pytest.mark.django_db
def test_imported_tournament_waits_until_swung() -> None:
    _imported()
    waiting = StoredSwings().stale()
    StoredSwings().keep(_TOURNAMENT, _SWUNG)

    assert waiting == (_TOURNAMENT,)
    assert not StoredSwings().stale()
    kept = Swing.objects.get()
    assert (kept.rush_ev, kept.final_others) == (500, 0.5)


@pytest.mark.django_db
def test_new_hands_make_a_tournament_wait_again() -> None:
    _imported()
    StoredSwings().keep(_TOURNAMENT, _SWUNG)
    _imported()

    assert StoredSwings().stale() == (_TOURNAMENT,)
    assert Swing.objects.count() == 1

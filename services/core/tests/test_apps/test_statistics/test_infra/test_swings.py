"""Tests of the swings of the tournaments kept by statistics."""

from typing import Final
from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.public.events import HistoriesImported
from server.apps.statistics.infra.swings import StaleSwings, StoredSwings
from server.apps.statistics.logic.swings import Swings
from server.common.outbox.relay import Envelope

_TOURNAMENT: Final = '200000001'
_MONEY: Final = (-1000, 500, 0, 1.75, 1.25, 0.5)
_EXTRAS: Final = (3, 1.5, -0.5, 0.25, 1, 0.75)
_SWUNG: Final = Swings(*_MONEY, *_EXTRAS)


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
    assert StoredSwings().kept() == {_TOURNAMENT: _SWUNG}


@pytest.mark.django_db
def test_new_hands_make_a_tournament_wait_again() -> None:
    _imported()
    StoredSwings().keep(_TOURNAMENT, _SWUNG)
    _imported()

    assert StoredSwings().stale() == (_TOURNAMENT,)
    assert list(StoredSwings().kept()) == [_TOURNAMENT]

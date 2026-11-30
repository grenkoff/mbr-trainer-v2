"""Tests of the spots kept in the database until Hero answers them."""

from typing import Final
from uuid import uuid7

import pytest

from server.apps.trainer.infra.deals import StoredDeals
from server.apps.trainer.logic.deals import Kept
from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.spots import Seat, Settings, Spot
from server.apps.trainer.logic.stacks import Table

_SPOT: Final = Spot(
    Table(9, 150, 300, 60, (4500, 6000, 7500)),
    Seat(2, 'call'),
    (1,),
    13,
    'As Kd',
    Decision((1, 2), (0.25, 0.75), (3.5, 3.0), 3.25),
)
_SETTINGS: Final = Settings(3, 'BB', 'call', (5, 20), 'medium', 'hrc')
_KEPT: Final = Kept(_SPOT, _SETTINGS)


@pytest.mark.django_db
def test_kept_spot_is_found_by_its_id() -> None:
    deals = StoredDeals()

    deal = deals.keep(_KEPT)

    assert deals.find(deal) == (_KEPT,)


@pytest.mark.django_db
def test_unknown_id_finds_nothing() -> None:
    assert StoredDeals().find(str(uuid7())) == ()

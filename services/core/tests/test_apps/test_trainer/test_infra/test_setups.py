"""Tests of the set-ups the trainer copies from the facts of histories."""

from typing import Final

import pytest

from server.apps.trainer.infra.setups import KeptSetups, StoredSetups
from server.apps.trainer.logic.stacks import Table
from tests.test_apps.uploads import imported

_TABLE: Final = Table(10, 600, 1200, 150, (12000, 8000, 7000))
_HEADS_UP: Final = Table(10, 600, 1200, 150, (9000, 9000))
_HAND: Final = 'BR1'


@pytest.mark.django_db
def test_set_ups_are_kept_once_whenever_they_come() -> None:
    KeptSetups().receive(imported(_HAND, 'BR2'))

    KeptSetups().receive(imported(_HAND))

    assert StoredSetups().tables(3) == (_TABLE, _TABLE)


@pytest.mark.django_db
def test_set_ups_are_given_by_their_players() -> None:
    KeptSetups().receive(imported(_HAND, stacks=_HEADS_UP.stacks))

    assert StoredSetups().tables(2) == (_HEADS_UP,)
    assert StoredSetups().tables(3) == ()


@pytest.mark.django_db
def test_set_ups_all_in_from_posting_are_left_out() -> None:
    KeptSetups().receive(imported(_HAND, forced=True))

    KeptSetups().receive(imported('BR2'))

    assert StoredSetups().tables(3) == (_TABLE,)

"""Tests of the dealer of overcalls of a shove and a call."""

from typing import Final

import pytest

from server.apps.trainer.logic import dealing, spots
from tests.test_apps.test_trainer import doubles

_BIG_BLIND: Final = 'BB'
_PUSHES: Final = (0.5, 1.0)


def test_overcaller_faces_a_shove_and_a_call() -> None:
    odds = doubles.Odds()
    dealer = doubles.ThreeHanded(_PUSHES).dealer(odds, overcalls=True)
    settings = doubles.settings(_BIG_BLIND, spots.OVERCALL, overcalls=True)

    spot = dealer.deal(settings)

    assert spot.seat == spots.Seat(2, spots.OVERCALL)
    assert spot.shover == (0, 1)
    assert spot.decision.key == (0, 1, 2)
    assert (((0, 1),), (0.25,)) in odds.asked


def test_overcalls_are_dealt_only_when_on() -> None:
    dealer = doubles.ThreeHanded(_PUSHES).dealer(doubles.Odds())

    with pytest.raises(dealing.UnfitSettingsError):
        dealer.deal(doubles.settings(_BIG_BLIND, spots.OVERCALL))


def test_any_decision_includes_overcalls_when_on() -> None:
    odds = doubles.Odds()
    dealer = doubles.ThreeHanded(_PUSHES).dealer(odds, overcalls=True)

    dealer.deal(doubles.settings(spots.ANY, spots.ANY, overcalls=True))

    seats = odds.asked[0]
    assert isinstance(seats, tuple)
    assert seats[-1] == spots.Seat(2, spots.OVERCALL)
    assert len(seats) == 5

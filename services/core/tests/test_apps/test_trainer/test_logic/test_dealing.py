"""Tests of the dealer of push/fold spots."""

import pytest

from server.apps.trainer.logic import dealing, spots
from tests.test_apps.test_trainer import doubles

_BUTTON = 'BTN'
_BIG_BLIND = 'BB'


def test_open_spot_asks_hero_to_shove() -> None:
    odds = doubles.Odds()
    table = doubles.ThreeHanded((0.5, 1.0))

    spot = table.dealer(odds).deal(doubles.settings(_BUTTON, spots.OPEN))

    assert spot.seat == spots.Seat(0, spots.OPEN)
    assert (spot.shover, spot.hand, spot.cards) == ((), 168, '2s 2h')
    assert spot.decision.key == (0,)
    assert table.deals == [(3, 0, 20)]
    assert odds.asked[1] == (1.5, 20)


def test_caller_faces_a_shove_by_its_line_weight() -> None:
    odds = doubles.Odds()
    dealer = doubles.ThreeHanded((0.5, 1.0)).dealer(odds)

    spot = dealer.deal(doubles.settings(_BIG_BLIND, spots.CALL))

    assert (spot.seat.index, spot.shover) == (2, (1,))
    assert spot.decision.key == (1, 2)
    assert ((0, 1), (0.25, 0.5)) in odds.asked


def test_line_nobody_takes_is_picked_by_chance() -> None:
    dealer = doubles.ThreeHanded((0, 0)).dealer(doubles.Odds())

    spot = dealer.deal(doubles.settings(_BIG_BLIND, spots.CALL))

    assert spot.shover == (0,)


def test_every_seat_and_decision_may_come_up() -> None:
    odds = doubles.Odds()
    dealer = doubles.ThreeHanded((0.5, 1.0)).dealer(odds)

    dealer.deal(doubles.settings(spots.ANY, spots.ANY))

    assert odds.asked[0] == (
        spots.Seat(0, spots.OPEN),
        spots.Seat(1, spots.OPEN),
        spots.Seat(1, spots.CALL),
        spots.Seat(2, spots.CALL),
    )


def test_spot_without_a_hand_in_band_is_redealt() -> None:
    table = doubles.ThreeHanded((0.5, 1.0))
    settings = doubles.settings(_BUTTON, spots.OPEN, 'hard')

    with pytest.raises(dealing.NoSpotError):
        table.dealer(doubles.Odds()).deal(settings)

    assert len(table.deals) == 8


def test_settings_no_seat_can_face_are_refused() -> None:
    dealer = doubles.ThreeHanded((0.5, 1.0)).dealer(doubles.Odds())

    with pytest.raises(dealing.UnfitSettingsError):
        dealer.deal(doubles.settings(_BIG_BLIND, spots.OPEN))

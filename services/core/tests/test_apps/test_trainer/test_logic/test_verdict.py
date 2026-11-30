"""Tests of the verdict on Hero's answer."""

from typing import Final

import pytest

from server.apps.trainer.logic import verdict
from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.spots import Seat, Spot
from server.apps.trainer.logic.stacks import Table

_HAND: Final = 7
_FOLD: Final = 3.2


def _spot(gain: float, fold: float = _FOLD) -> Spot:
    """Returns a spot where Hero's hand gains so much by playing, and plays 0.4."""
    gains = tuple(gain if index == _HAND else 0.0 for index in range(169))
    plays = tuple(0.4 if index == _HAND else 0.0 for index in range(169))
    decision = Decision((0,), plays, gains, fold)
    table = Table(9, 150, 300, 60, (4500, 6000, 7500))
    return Spot(table, Seat(0, 'open'), (), _HAND, 'As 8s', decision)


@pytest.mark.parametrize(
    ('gain', 'choice', 'outcome', 'cost'),
    [
        (3.25, verdict.PLAY, verdict.RIGHT, 0),
        (3.25, verdict.FOLD, verdict.WRONG, 0.05),
        (3.1, verdict.FOLD, verdict.RIGHT, 0),
        (3.1, verdict.PLAY, verdict.WRONG, 0.1),
        (3.204, verdict.FOLD, verdict.CLOSE, 0.004),
        (3.195, verdict.PLAY, verdict.CLOSE, 0.005),
        (_FOLD, verdict.FOLD, verdict.RIGHT, 0),
    ],
)
def test_answer_is_right_close_or_wrong(
    gain: float,
    choice: str,
    outcome: str,
    cost: float,
) -> None:
    judged = verdict.Answer(_spot(gain), choice).verdict()

    assert judged.outcome == outcome
    assert judged.cost == pytest.approx(cost)


def test_half_a_cent_apart_is_a_mistake() -> None:
    judged = verdict.Answer(_spot(0.005, 0), verdict.FOLD).verdict()

    assert judged.outcome == verdict.WRONG


def test_verdict_shows_both_values_and_the_share() -> None:
    judged = verdict.Answer(_spot(3.25), verdict.FOLD).verdict()

    assert (judged.best, judged.play, judged.fold) == (verdict.PLAY, 3.25, _FOLD)
    assert judged.share == 0.4

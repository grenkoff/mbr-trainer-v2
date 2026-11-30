"""Tests of the decisions of a solution."""

import pytest

from server.apps.trainer.logic.solving import Decision


def _decision(played: set[int]) -> Decision:
    """Returns a decision that plays the classes given and folds the rest."""
    plays = tuple(float(index in played) for index in range(169))
    return Decision((0,), plays, plays, 0.5)


@pytest.mark.parametrize(
    ('played', 'share'),
    [
        ({0}, 6 / 1326),
        ({1}, 4 / 1326),
        ({13}, 12 / 1326),
        (set(range(169)), 1),
    ],
)
def test_share_counts_every_hand_by_its_combos(played: set[int], share: float) -> None:
    assert _decision(played).share() == pytest.approx(share)

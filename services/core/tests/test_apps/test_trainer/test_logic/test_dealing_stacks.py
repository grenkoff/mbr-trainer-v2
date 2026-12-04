"""Tests of the sources of stacks the dealer deals from."""

from typing import Final, final

import pytest

from server.apps.trainer.logic import dealing, spots
from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.stacks import Bounds, Table, UnfitStacksError
from tests.test_apps.test_trainer import doubles

_PUSHES: Final = (0.5, 1.0)
_BUTTON: Final = 'BTN'


@final
class _Unfit:
    """Stacks that never fit."""

    def deal(self, players: int, hero: int, bounds: Bounds) -> Table:
        """Refuses every request."""
        raise UnfitStacksError(players, hero, bounds)


def test_stacks_come_from_the_settings() -> None:
    table = doubles.ThreeHanded(_PUSHES)
    sources = {spots.RANDOM: doubles.ThreeHanded(_PUSHES), spots.HISTORY: table}
    dealer = dealing.Dealer(
        doubles.Odds(),
        sources,
        {False: {doubles.MODEL: table}},
        DIFFICULTIES,
    )

    dealer.deal(doubles.settings(_BUTTON, spots.OPEN, stacks=spots.HISTORY))

    assert table.deals == [(3, 0, (1.5, 20))]


def test_stacks_that_do_not_fit_are_redealt() -> None:
    table = doubles.ThreeHanded(_PUSHES)
    sources = {spots.RANDOM: _Unfit()}
    dealer = dealing.Dealer(
        doubles.Odds(),
        sources,
        {False: {doubles.MODEL: table}},
        DIFFICULTIES,
    )

    with pytest.raises(dealing.NoSpotError):
        dealer.deal(doubles.settings(_BUTTON, spots.OPEN))

"""Tests of the classes of starting hands and the difficulties that deal them."""

import pytest

from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.hands import CLASSES, Hand


@pytest.mark.parametrize(
    ('index', 'label'),
    [(0, 'AA'), (1, 'AKs'), (13, 'AKo'), (12, 'A2s'), (156, 'A2o'), (168, '22')],
)
def test_classes_are_labelled_by_their_place(index: int, label: str) -> None:
    assert Hand(index).label() == label


@pytest.mark.parametrize(
    ('index', 'combo', 'count'),
    [(0, 'As Ah', 6), (1, 'Ah Kh', 4), (13, 'As Kd', 12)],
)
def test_classes_hold_their_combos(index: int, combo: str, count: int) -> None:
    combos = Hand(index).combos()

    assert combo in combos
    assert len(set(combos)) == count


def test_the_grid_holds_every_combo() -> None:
    combos = {combo for index in range(CLASSES) for combo in Hand(index).combos()}

    assert len(combos) == 1326


def test_natural_deals_every_hand() -> None:
    assert DIFFICULTIES['natural'].hands([0.5] * CLASSES) == tuple(range(CLASSES))


def test_bands_deal_the_hands_of_their_cost() -> None:
    gaps = [-0.2, 0.1, 0.0999, 0.03, -0.0299, 0]

    picked = {name: DIFFICULTIES[name].hands(gaps) for name in ('easy', 'medium', 'hard')}

    assert picked == {'easy': (0, 1), 'medium': (2, 3), 'hard': (4, 5)}

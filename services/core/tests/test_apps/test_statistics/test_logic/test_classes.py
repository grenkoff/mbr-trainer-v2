"""Tests of the classes of starting hands read from two cards."""

import pytest

from server.apps.statistics.logic.classes import Cell, Holding


@pytest.mark.parametrize(
    ('cards', 'label', 'combos'),
    [
        (('Ah', 'Kh'), 'AKs', 4),
        (('Kd', 'As'), 'AKo', 12),
        (('7c', '7d'), '77', 6),
        (('2s', '3s'), '32s', 4),
    ],
)
def test_cards_give_the_class_of_hands(
    cards: tuple[str, str],
    label: str,
    combos: int,
) -> None:
    cell = Cell(Holding(cards).index())

    assert (cell.label(), cell.combos()) == (label, combos)


def test_grid_holds_every_combo() -> None:
    combos = [Cell(index).combos() for index in range(169)]

    assert sum(combos) == 1326

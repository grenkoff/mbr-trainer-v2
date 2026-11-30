"""Tests of the run-outs of shown hands in the Rust extension module."""

from typing import Final

import pytest
from solver import Showdown

_KINGS: Final = ('Ks', 'Kc')
_TURN: Final = ('2c', '7d', '9h', 'Js')
_BEATEN: Final = ([0, 1], [1, 0])
_CHANCES: Final = (42 / 44, 2 / 44)


def test_turn_runs_out_over_every_river() -> None:
    outcomes = Showdown([('Ah', 'Ad'), _KINGS], _TURN)()

    chances = [chance for _, chance in outcomes]
    assert tuple(beaten for beaten, _ in outcomes) == _BEATEN
    assert chances == pytest.approx(_CHANCES)


def test_text_that_is_no_card_is_refused() -> None:
    with pytest.raises(ValueError, match='1x'):
        Showdown([('1x', 'Ad'), _KINGS], [])()


def test_card_dealt_twice_is_refused() -> None:
    with pytest.raises(ValueError, match='twice'):
        Showdown([('Ah', 'Ad'), ('Ah', 'Kc')], [])()

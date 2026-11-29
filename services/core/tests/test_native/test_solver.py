"""Tests of the push/fold solver of the Rust extension module."""

from solver import FinalTable

_SHOVE = [0]
_CALL = [0, 1]
_ACES = 0


def test_solver_gives_the_shove_and_the_call_of_heads_up() -> None:
    decisions = FinalTable([9000, 6000], [750, 1350], [4, 3, 2], (0.945, True))(False)

    keys = [key for key, _, _, _ in decisions]
    assert keys == [_SHOVE, _CALL]


def test_aces_always_shove_and_are_worth_more_than_folding() -> None:
    decisions = FinalTable([9000, 6000], [750, 1350], [4, 3, 2], (0.945, True))(False)

    _, play, gain, fold = decisions[0]
    assert play[_ACES] > 0.99
    assert gain[_ACES] > fold
    assert len(play) == len(gain) == 169

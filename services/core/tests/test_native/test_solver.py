"""Tests of the push/fold solver of the Rust extension module."""

from typing import TYPE_CHECKING, Final

import pytest
from solver import FinalTable

if TYPE_CHECKING:
    from solver import Decision

_PRIZES: Final = (4, 3, 2)
_BOUNTY: Final = (0.945, True)
_ACES: Final = 0


def _heads_up() -> list[Decision]:
    """Solves the heads-up of 9000 chips against 6000 at blinds of 600/1200."""
    return FinalTable([9000, 6000], [750, 1350], _PRIZES, _BOUNTY)()


def test_heads_up_has_a_shove_and_a_call() -> None:
    keys = [key for key, _, _, _ in _heads_up()]

    assert keys == [[0], [0, 1]]


def test_aces_shove_and_beat_a_fold() -> None:
    _, play, gain, fold = _heads_up()[0]

    assert play[_ACES] == pytest.approx(1)
    assert gain[_ACES] > fold
    assert len(play) == len(gain) == 169


def test_player_all_in_from_posting_plays() -> None:
    stacks = (800, 20000, 6000, 9000)
    posted = (800, 175, 175, 1575)
    table = FinalTable(stacks, posted, _PRIZES, _BOUNTY)

    _, play, _, _ = table()[0]

    assert min(play) == pytest.approx(1)

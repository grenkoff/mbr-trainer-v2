"""Tests of the preflop of a player other than Hero."""

import pytest

from server.apps.statistics.logic.preflop import Move, Seen
from tests.test_apps.test_statistics import moves


def _villain(*played: Move, cards: tuple[str, ...] = ('9s', '9c')) -> Seen:
    """Returns a hand seen by the first villain in the big blind."""
    return Seen(final=True, position='BB', depth=8, moves=played, player='v1', cards=cards)


def test_villain_counts_his_own_moves() -> None:
    seen = _villain(moves.hero(moves.RAISE, all_in=True), moves.villain(moves.CALL))

    counts = seen.counts()

    assert counts[moves.VS_SHOVE_OPP] == 1
    assert counts[moves.VS_SHOVE_CALL] == 1


@pytest.mark.parametrize(
    ('played', 'showed'),
    [
        ((moves.hero(moves.RAISE, all_in=True), moves.villain(moves.CALL)), ('call',)),
        ((moves.hero(moves.FOLD), moves.villain(moves.RAISE, all_in=True)), ('shove',)),
        ((moves.hero(moves.RAISE), moves.villain(moves.CALL)), ()),
    ],
)
def test_shown_call_and_shove_are_told(
    played: tuple[Move, ...],
    showed: tuple[str, ...],
) -> None:
    assert _villain(*played).showed() == showed


def test_hand_not_shown_is_not_told() -> None:
    played = (moves.hero(moves.RAISE, all_in=True), moves.villain(moves.CALL))

    assert not _villain(*played, cards=()).showed()

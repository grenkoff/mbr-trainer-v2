"""Tests of the preflop of a player other than Hero."""

from typing import Final

import pytest

from server.apps.statistics.logic.preflop import Move, Seen
from tests.test_apps.test_statistics import moves

_SHOVED: Final = moves.hero(moves.RAISE, all_in=True)
_CALLED: Final = moves.villain(moves.CALL)
_FOLDED: Final = moves.hero(moves.FOLD)
_OPENED: Final = moves.villain(moves.RAISE, all_in=True)
_NINES: Final = ('9s', '9c')


def _villain(*played: Move, cards: tuple[str, ...] = _NINES) -> Seen:
    """Returns a hand seen by the first villain in the big blind."""
    return Seen(
        final=True,
        position='BB',
        depth=8,
        moves=played,
        player='v1',
        cards=cards,
    )


def test_villain_counts_his_own_moves() -> None:
    counts = _villain(_SHOVED, _CALLED).counts()

    assert counts[moves.VS_SHOVE_OPP] == 1
    assert counts[moves.VS_SHOVE_CALL] == 1


@pytest.mark.parametrize(
    ('played', 'showed'),
    [
        ((_SHOVED, _CALLED), ('call',)),
        ((_FOLDED, _OPENED), ('shove',)),
        ((moves.hero(moves.RAISE), _CALLED), ()),
    ],
)
def test_shown_call_and_shove_are_told(
    played: tuple[Move, ...],
    showed: tuple[str, ...],
) -> None:
    assert _villain(*played).showed() == showed


def test_hand_not_shown_is_not_told() -> None:
    assert not _villain(_SHOVED, _CALLED, cards=()).showed()

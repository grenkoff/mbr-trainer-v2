"""Tests of Hero's preflop counts in one hand."""

from typing import Final

import pytest

from server.apps.statistics.logic.preflop import Move
from tests.test_apps.test_statistics import moves

_BIG_BLIND: Final = 'BB'
_DEALT: Final = frozenset((moves.HANDS,))
_PLAYED: Final = frozenset((moves.HANDS, moves.VPIP, moves.PFR))


def test_raise_first_in_is_counted() -> None:
    folded = moves.villain(moves.FOLD)

    taken = moves.taken('CO', folded, moves.hero(moves.RAISE))

    assert taken == {*_PLAYED, moves.RFI_OPP, moves.RFI}


@pytest.mark.parametrize(
    ('move', 'counted'),
    [
        (
            moves.hero(moves.RAISE, all_in=True),
            {*_PLAYED, moves.RFI, moves.OPEN_SHOVE},
        ),
        (moves.hero(moves.CALL), {*_DEALT, moves.VPIP, moves.LIMP}),
        (moves.hero(moves.FOLD), _DEALT),
    ],
)
def test_open_shove_limp_and_fold_are_counted(
    move: Move,
    counted: set[str],
) -> None:
    assert moves.taken('BTN', move) == {*counted, moves.RFI_OPP}


def test_big_blind_has_no_raise_first_in() -> None:
    limped = moves.villain(moves.CALL)

    assert moves.taken(_BIG_BLIND, limped, moves.hero(moves.CHECK)) == _DEALT


def test_one_raise_is_faced() -> None:
    shove = moves.hero(moves.RAISE, all_in=True)

    taken = moves.taken(_BIG_BLIND, moves.villain(moves.RAISE), shove)

    assert taken == {*_PLAYED, moves.THREEBET_OPP, moves.THREEBET}


@pytest.mark.parametrize(
    ('answer', 'called'),
    [
        (moves.hero(moves.CALL, all_in=True), {moves.VS_SHOVE_CALL}),
        (moves.hero(moves.RAISE, all_in=True), {moves.VS_SHOVE_CALL}),
        (moves.hero(moves.FOLD), set()),
    ],
)
def test_one_shove_is_faced(answer: Move, called: set[str]) -> None:
    shove = moves.villain(moves.RAISE, all_in=True)

    taken = moves.taken('SB', shove, answer)

    assert taken - _PLAYED == {moves.VS_SHOVE_OPP, *called}


@pytest.mark.parametrize(
    'before',
    [
        (moves.villain(moves.RAISE, all_in=True), moves.other(moves.CALL)),
        (moves.villain(moves.RAISE), moves.other(moves.RAISE)),
        (moves.villain(moves.RAISE), moves.other(moves.CALL)),
    ],
)
def test_more_than_one_bet_faced_is_no_chance(before: tuple[Move, ...]) -> None:
    assert moves.taken(_BIG_BLIND, *before, moves.hero(moves.FOLD)) == _DEALT


def test_all_in_from_posting_counts_the_hand_only() -> None:
    assert moves.taken(_BIG_BLIND, moves.villain(moves.CALL)) == _DEALT

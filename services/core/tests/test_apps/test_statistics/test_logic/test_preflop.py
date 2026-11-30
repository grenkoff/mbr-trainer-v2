"""Tests of Hero's preflop counts in one hand."""

from typing import Final

import pytest

from server.apps.statistics.logic.preflop import Move, Seen

_HERO: Final = 'Hero'
_VILLAIN: Final = 'v1'
_OTHER: Final = 'v2'


def _counts(position: str, *moves: Move) -> dict[str, int]:
    """Returns the counts of a hand Hero played at a position, the zeros left out."""
    counted = Seen(final=False, position=position, depth=12, moves=moves).counts()
    return {key: count for key, count in counted.items() if count}


def test_raise_first_in_is_counted() -> None:
    counts = _counts('CO', Move(_VILLAIN, 'fold', False), Move(_HERO, 'raise', False))

    assert counts == {'hands': 1, 'vpip': 1, 'pfr': 1, 'rfi_opp': 1, 'rfi': 1}


@pytest.mark.parametrize(
    ('move', 'taken'),
    [
        (Move(_HERO, 'raise', True), {'vpip': 1, 'pfr': 1, 'rfi': 1, 'open_shove': 1}),
        (Move(_HERO, 'call', False), {'vpip': 1, 'limp': 1}),
        (Move(_HERO, 'fold', False), {}),
    ],
)
def test_open_shove_limp_and_fold_are_counted(move: Move, taken: dict[str, int]) -> None:
    assert _counts('BTN', move) == {'hands': 1, 'rfi_opp': 1, **taken}


def test_big_blind_has_no_raise_first_in() -> None:
    counts = _counts('BB', Move(_VILLAIN, 'call', False), Move(_HERO, 'check', False))

    assert counts == {'hands': 1}


def test_one_raise_is_faced() -> None:
    counts = _counts('BB', Move(_VILLAIN, 'raise', False), Move(_HERO, 'raise', True))

    assert counts == {'hands': 1, 'vpip': 1, 'pfr': 1, 'threebet_opp': 1, 'threebet': 1}


@pytest.mark.parametrize(
    ('answer', 'called'),
    [
        (Move(_HERO, 'call', True), 1),
        (Move(_HERO, 'raise', True), 1),
        (Move(_HERO, 'fold', False), 0),
    ],
)
def test_one_shove_is_faced(answer: Move, called: int) -> None:
    counts = _counts('SB', Move(_VILLAIN, 'raise', True), answer)

    assert (counts['vs_shove_opp'], counts.get('vs_shove_call', 0)) == (1, called)


@pytest.mark.parametrize(
    'before',
    [
        (Move(_VILLAIN, 'raise', True), Move(_OTHER, 'call', False)),
        (Move(_VILLAIN, 'raise', False), Move(_OTHER, 'raise', False)),
        (Move(_VILLAIN, 'raise', False), Move(_OTHER, 'call', False)),
    ],
)
def test_more_than_one_bet_faced_is_no_chance(before: tuple[Move, ...]) -> None:
    counts = _counts('BB', *before, Move(_HERO, 'fold', False))

    assert counts == {'hands': 1}


def test_all_in_from_posting_counts_the_hand_only() -> None:
    assert _counts('BB', Move(_VILLAIN, 'call', False)) == {'hands': 1}

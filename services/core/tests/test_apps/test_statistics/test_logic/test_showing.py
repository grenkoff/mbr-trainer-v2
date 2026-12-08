"""Tests of the hands the opponents showed, counted on the grid."""

from typing import Final

from server.apps.statistics.logic.classes import Cell
from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.showing import Showing, Sight
from tests.test_apps.test_statistics import moves

_SHOVE: Final = moves.villain(moves.RAISE, all_in=True)
_CALL: Final = moves.villain(moves.CALL)
_CALLED: Final = (moves.hero(moves.RAISE, all_in=True), _CALL)
_OPENED: Final = (moves.hero(moves.FOLD), _SHOVE)
_NINES: Final = ('9s', '9c')
_ACES: Final = ('Ah', 'Ad')
_SUITED: Final = ('Ah', 'Kh')
_CALLS: Final = Sight(final=True, kind='call')


def _seen(
    cards: tuple[str, ...],
    depth: float = 7,
    *,
    final: bool = True,
    opened: bool = False,
) -> Seen:
    """Returns a hand of the first villain in the big blind, a call of a shove."""
    return Seen(
        final=final,
        position='BB',
        depth=depth,
        moves=_OPENED if opened else _CALLED,
        player='v1',
        cards=cards,
    )


def _labels(counts: tuple[int, ...]) -> dict[str, int]:
    """Returns the classes shown with the times each was."""
    shown = ((index, count) for index, count in enumerate(counts) if count)
    return {Cell(index).label(): count for index, count in shown}


def test_calls_shown_are_counted_by_class() -> None:
    seen = (
        _seen(_NINES),
        _seen(('9h', '9d'), depth=13),
        _seen(_SUITED, opened=True),
        _seen(_ACES, final=False),
        _seen(()),
    )

    counts = Showing(seen).counts(_CALLS)

    assert _labels(counts) == {'99': 2}
    assert len(counts) == 169


def test_open_shoves_shown_are_counted_apart() -> None:
    seen = (_seen(_NINES), _seen(_SUITED, opened=True))

    counts = Showing(seen).counts(Sight(final=True, kind='shove'))

    assert _labels(counts) == {'AKs': 1}


def test_one_stack_shown_is_chosen() -> None:
    seen = (_seen(_NINES, depth=13), _seen(_ACES, depth=6))
    showing = Showing(seen)

    chosen = showing.counts(Sight(final=True, kind='call', depth='12-15bb'))

    assert _labels(chosen) == {'99': 1}


def test_piles_count_as_the_hands_shown_in_them() -> None:
    showing = Showing((
        _seen(_NINES),
        _seen(('9h', '9d'), depth=6.5),
        _seen(_SUITED, opened=True),
        _seen(_ACES, final=False),
        _seen(()),
    ))
    sights = (
        _CALLS,
        Sight(final=True, kind='shove'),
        Sight(final=False, kind='call', depth='5-8bb'),
    )

    piles = showing.pooled()

    assert len(piles) == 3
    assert [Showing(piles).counts(one) for one in sights] == [
        showing.counts(one) for one in sights
    ]

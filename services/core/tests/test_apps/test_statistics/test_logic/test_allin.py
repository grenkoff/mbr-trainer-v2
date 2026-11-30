"""Tests of the outcomes of a hand, run out when its all-in was shown."""

from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.statistics.logic.allin import Allin, Deal, Outcome

_SHORT: Final = 'a'
_MIDDLE: Final = 'b'
_DEEP: Final = 'c'
_PLAYERS: Final = (_SHORT, _MIDDLE, _DEEP)
_STACKS: Final = MappingProxyType({_SHORT: 1000, _MIDDLE: 3000, _DEEP: 5000})
_PUT: Final = MappingProxyType({_SHORT: 1000, _MIDDLE: 3000, _DEEP: 3000})
_ACES: Final = ('Ah', 'Ad')
_KINGS: Final = ('Kh', 'Kd')
_QUEENS: Final = ('Qh', 'Qd')
_CARDS: Final = MappingProxyType({_SHORT: _ACES, _MIDDLE: _KINGS, _DEEP: _QUEENS})
_BOARD: Final = ('2c', '7d', '9h', 'Js', '3s')
_SHORT_WINS: Final = ((0, 1, 2), 0.5)
_DEEP_WINS: Final = ((2, 1, 0), 0.5)
_DEEP_ALONE: Final = MappingProxyType({_SHORT: 0, _MIDDLE: 0, _DEEP: 9000})
_BY_DEEP: Final = ((_DEEP, 1),)
_KNOCKED: Final = MappingProxyType({_SHORT: _BY_DEEP, _MIDDLE: _BY_DEEP})
_TIE: Final = ((2, 0, 0), 1.0)
_DEEP_ALL: Final = ((2, 1, 0), 1.0)

type Beaten = tuple[tuple[tuple[int, ...], float], ...]


@final
@attrs.define(slots=True, frozen=True)
class _Boards:
    """Run-outs that give fixed outcomes by the number of cards dealt."""

    _outcomes: Mapping[int, Beaten]

    def outcomes(
        self,
        holes: Sequence[tuple[str, ...]],
        board: Sequence[str],
    ) -> Beaten:
        """Returns the outcomes fixed for a board of so many cards."""
        return self._outcomes[len(board)]


def _allin(
    boards: Mapping[int, Beaten],
    shown: Mapping[str, tuple[str, ...]] = _CARDS,
    last: str = 'PRE',
) -> Allin:
    """Returns a hand of three players all-in, run out by fixed boards."""
    deal = Deal(_STACKS, _PUT, _PLAYERS, shown, _BOARD, last, {_DEEP: 7000})
    return Allin(deal, _Boards(boards))


def test_shown_allin_runs_out_over_every_pot() -> None:
    outcomes = _allin({0: (_SHORT_WINS, _DEEP_WINS)}).outcomes()

    assert outcomes == (
        Outcome(0.5, {_SHORT: 3000, _MIDDLE: 4000, _DEEP: 2000}, {}),
        Outcome(0.5, _DEEP_ALONE, _KNOCKED),
    )


def test_tie_splits_the_pot_and_the_bounty() -> None:
    outcome = _allin({0: (_TIE,)}).outcomes()[0]

    assert outcome.stacks == {_SHORT: 0, _MIDDLE: 3500, _DEEP: 5500}
    assert outcome.knockouts == {_SHORT: ((_MIDDLE, 0.5), (_DEEP, 0.5))}


def test_actual_outcome_is_the_full_board() -> None:
    allin = _allin({0: (), 5: (_DEEP_ALL,)})

    assert allin.adjusted()
    assert allin.actual().stacks == _DEEP_ALONE


def test_hand_not_all_shown_counts_as_it_went() -> None:
    allin = _allin({}, shown={_SHORT: _ACES})

    outcomes = allin.outcomes()

    assert not allin.adjusted()
    assert outcomes == (Outcome(1, _DEEP_ALONE, _KNOCKED),)


def test_allin_on_the_river_is_not_run_out() -> None:
    assert not _allin({}, last='RIVER').adjusted()

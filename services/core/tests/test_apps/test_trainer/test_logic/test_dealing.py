"""Tests of the dealer of push/fold spots."""

from collections.abc import Sequence
from typing import Final, final

import attrs
import pytest

from server.apps.trainer.logic import dealing
from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.solving import Decision, Solved
from server.apps.trainer.logic.stacks import Table

_TABLE: Final = Table(9, 150, 300, 60, (4500, 6000, 7500))
_MODEL: Final = 'hrc'


def _decision(key: tuple[int, ...], play: float) -> Decision:
    """Returns a decision that plays every class alike and gains half a buy-in."""
    return Decision(key, tuple(play for _ in range(169)), tuple(1.0 for _ in range(169)), 0.5)


@final
@attrs.define(slots=True)
class _Odds:
    """Odds that write down what was asked, take the first choice and the last weighed."""

    asked: list[object] = attrs.Factory(list)

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Takes the first option."""
        self.asked.append(tuple(options))
        return options[0]

    def choices[Option](
        self,
        options: Sequence[Option],
        weights: Sequence[float],
    ) -> list[Option]:
        """Takes the last option."""
        self.asked.append((tuple(options), tuple(weights)))
        return [options[-1]]

    def uniform(self, low: float, high: float) -> float:
        """Takes the high end."""
        self.asked.append((low, high))
        return high


@final
@attrs.define(slots=True)
class _Table:
    """Stacks and a model that deal and solve the same table, and remember the deals."""

    pushes: tuple[float, float]
    deals: list[tuple[int, int, float]] = attrs.Factory(list)

    def deal(self, players: int, hero: int, depth: float) -> Table:
        """Writes the request down and returns the table."""
        self.deals.append((players, hero, depth))
        return _TABLE

    def solve(self, table: Table) -> Solved:
        """Returns the decisions of three players, the first two shoving as given."""
        first, second = self.pushes
        return Solved(
            (0, 1, 2),
            (
                _decision((0,), first),
                _decision((1,), second),
                _decision((0, 1), 0.5),
                _decision((0, 2), 0.5),
                _decision((1, 2), 0.5),
            ),
        )

    def dealer(self, odds: _Odds) -> dealing.Dealer:
        """Returns a dealer of this table."""
        return dealing.Dealer(odds, self, {_MODEL: self}, DIFFICULTIES)


def _settings(position: str, kind: str, difficulty: str = 'natural') -> dealing.Settings:
    """Returns settings of three players at depths from 1 to 20 bb."""
    return dealing.Settings(3, position, kind, (1, 20), difficulty, _MODEL)


def test_open_spot_asks_hero_to_shove() -> None:
    odds = _Odds()
    table = _Table((0.5, 1.0))

    spot = table.dealer(odds).deal(_settings('BTN', 'open'))

    assert (spot.hero, spot.kind, spot.shover) == (0, 'open', ())
    assert (spot.hand, spot.cards) == (168, '2s 2h')
    assert (spot.plays[0], spot.fold) == (0.5, 0.5)
    assert table.deals == [(3, 0, 20)]
    assert odds.asked[1] == (1.5, 20)


def test_caller_faces_a_shove_as_often_as_its_line() -> None:
    odds = _Odds()

    spot = _Table((0.5, 1.0)).dealer(odds).deal(_settings('BB', 'call'))

    assert (spot.hero, spot.kind, spot.shover) == (2, 'call', (1,))
    assert ((0, 1), (0.25, 0.5)) in odds.asked


def test_line_nobody_takes_is_picked_by_chance() -> None:
    spot = _Table((0, 0)).dealer(_Odds()).deal(_settings('BB', 'call'))

    assert spot.shover == (0,)


def test_every_seat_and_decision_may_come_up() -> None:
    odds = _Odds()

    _Table((0.5, 1.0)).dealer(odds).deal(_settings('any', 'any'))

    assert odds.asked[0] == ((0, 'open'), (1, 'open'), (1, 'call'), (2, 'call'))


def test_spot_without_a_hand_of_the_difficulty_is_dealt_again() -> None:
    table = _Table((0.5, 1.0))

    with pytest.raises(dealing.NoSpotError):
        table.dealer(_Odds()).deal(_settings('BTN', 'open', 'hard'))

    assert len(table.deals) == 8


def test_settings_no_seat_can_face_are_refused() -> None:
    with pytest.raises(dealing.UnfitSettingsError):
        _Table((0.5, 1.0)).dealer(_Odds()).deal(_settings('BB', 'open'))

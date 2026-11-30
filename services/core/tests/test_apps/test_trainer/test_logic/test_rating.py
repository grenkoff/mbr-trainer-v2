"""Tests of the Elo rating of the answers."""

from typing import Final

import pytest

from server.apps.trainer.logic.rating import Game, Ladder, Standing

_EVEN: Final = 0.03
_EASY_SURE: Final = 1 / (1 + 10**-1.75)
_FARCE_SURE: Final = 1 / (1 + 10**-2.75)
_AHEAD_GAIN: Final = 40 * (1 - 1 / (1 + 10**-0.05))


@pytest.mark.parametrize(
    ('game', 'change'),
    [
        (Game(4, _EVEN, won=True), 20),
        (Game(4, _EVEN, won=False), -20),
        (Game(4, 0.3, won=True), 40 * (1 - _EASY_SURE)),
        (Game(4, 0.3, won=False), -40 * _EASY_SURE),
        (Game(4, 3.0, won=False), -40 * _FARCE_SURE),
    ],
)
def test_rating_follows_the_strength_of_the_spot(game: Game, change: float) -> None:
    standing = Standing().after(game)

    assert standing.rating == pytest.approx(1500 + change)
    assert standing.games == 1


def test_k_drops_after_thirty_answers() -> None:
    early, settled = Standing(1500, 29), Standing(1500, 30)
    won = Game(4, _EVEN, won=True)

    assert (early.provisional(), settled.provisional()) == (True, False)
    assert early.after(won).rating == pytest.approx(1520)
    assert settled.after(won).rating == pytest.approx(1510)


def test_close_answers_leave_the_rating() -> None:
    standing = Standing(1600, 3).after(Game(4, 0.0049, won=False))

    assert standing == Standing(1600, 4)


def test_half_a_cent_apart_is_rated() -> None:
    assert Standing().after(Game(4, 0.005, won=False)).rating < 1500


def test_ladder_rates_every_table_size_apart() -> None:
    games = (
        Game(4, _EVEN, won=True),
        Game(3, _EVEN, won=False),
        Game(4, _EVEN, won=True),
    )

    ratings = Ladder().ratings(games)

    assert ratings[:2] == (1520, 1480)
    assert ratings[2] == pytest.approx(1520 + _AHEAD_GAIN)

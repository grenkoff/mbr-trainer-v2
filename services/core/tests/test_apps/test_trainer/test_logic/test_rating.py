"""Tests of the Elo rating of the answers."""

import pytest

from server.apps.trainer.logic.rating import Game, Ladder, Standing


@pytest.mark.parametrize(
    ('gap', 'won', 'change'),
    [
        (0.03, True, 20),
        (0.03, False, -20),
        (0.3, True, 40 / (1 + 10**1.75)),
        (0.3, False, -40 / (1 + 10**-1.75)),
        (3.0, False, -40 / (1 + 10**-2.75)),
    ],
)
def test_rating_follows_the_strength_of_the_spot(
    gap: float,
    won: bool,
    change: float,
) -> None:
    standing = Standing().after(Game(4, gap, won))

    assert standing.rating == pytest.approx(1500 + change)
    assert standing.games == 1


@pytest.mark.parametrize(('games', 'change', 'provisional'), [(29, 20, True), (30, 10, False)])
def test_k_drops_after_thirty_answers(games: int, change: float, provisional: bool) -> None:
    standing = Standing(1500, games)

    assert standing.provisional() is provisional
    assert standing.after(Game(4, 0.03, True)).rating == pytest.approx(1500 + change)


def test_close_answers_leave_the_rating() -> None:
    standing = Standing(1600, 3).after(Game(4, 0.0049, False))

    assert standing == Standing(1600, 4)


def test_half_a_cent_apart_is_rated() -> None:
    assert Standing().after(Game(4, 0.005, False)).rating < 1500


def test_ladder_rates_every_table_size_apart() -> None:
    games = (Game(4, 0.03, True), Game(3, 0.03, False), Game(4, 0.03, True))

    ratings = Ladder().ratings(games)

    assert ratings[:2] == (1520, 1480)
    assert ratings[2] == pytest.approx(1520 + 40 * (1 - 1 / (1 + 10 ** -0.05)))

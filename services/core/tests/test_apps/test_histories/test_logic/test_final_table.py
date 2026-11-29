"""Tests of the set-ups that final-table hands give."""

import pytest

from server.apps.histories.logic.final_table import FinalTable, UnfitHandError
from server.apps.histories.logic.hand_text import HandText
from server.apps.histories.public.setups import Setup
from tests.test_apps.test_histories.samples import (
    FINAL_TABLE,
    FORCED,
    HEADS_UP,
    RUSH,
)


def test_final_table_gives_stacks_in_preflop_order() -> None:
    setup = FinalTable(HandText(FINAL_TABLE).hand()).setup()

    assert setup == Setup(
        hand='BR1000000001',
        tournament='200000001',
        level=10,
        small_blind=600,
        big_blind=1200,
        ante=150,
        stacks=(12500, 18000, 9350, 6150),
        forced=False,
        hero=1,
        hero_cards=('Ah', 'Kd'),
    )


def test_heads_up_puts_the_small_blind_first() -> None:
    setup = FinalTable(HandText(HEADS_UP).hand()).setup()

    assert (setup.stacks, setup.hero) == ((31000, 5000), 0)


def test_player_all_in_from_posting_makes_it_forced() -> None:
    setup = FinalTable(HandText(FORCED).hand()).setup()

    assert (setup.stacks, setup.forced, setup.hero) == (
        (20000, 6000, 800, 9000),
        True,
        0,
    )


@pytest.mark.parametrize(
    'text',
    [
        RUSH,
        FORCED.replace('(6,000 in chips)', '(150 in chips)'),
        FINAL_TABLE.replace('Hero', 'Zero'),
        FINAL_TABLE.replace('posts big blind', 'posts a dead blind'),
    ],
)
def test_hand_outside_push_fold_gives_no_set_up(text: str) -> None:
    with pytest.raises(UnfitHandError):
        FinalTable(HandText(text).hand()).setup()

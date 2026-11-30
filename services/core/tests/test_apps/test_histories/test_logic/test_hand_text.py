"""Tests of the hand texts of GG hand histories."""

import datetime as dt

import pytest

from server.apps.histories.logic.hand_text import HandText, UnreadableHandError
from server.apps.histories.public.hands import Action, Seat
from tests.test_apps.test_histories.samples import (
    FINAL_TABLE,
    HEADS_UP,
    POSTFLOP,
    RUSH,
)

_HERO = 'Hero'


def test_hand_text_reads_the_header() -> None:
    hand = HandText(FINAL_TABLE).hand()

    assert (hand.number, hand.tournament, hand.level) == (
        'BR1000000001',
        '200000001',
        10,
    )
    assert (hand.small_blind, hand.big_blind, hand.ante) == (600, 1200, 150)
    assert hand.played_at == dt.datetime(
        2026,
        10,
        18,
        20,
        15,
        4,
        tzinfo=dt.UTC,
    )


def test_hand_text_reads_seats_and_positions() -> None:
    hand = HandText(FINAL_TABLE).hand()

    assert hand.seats == (
        Seat(name='a1b2c3d4', stack=12500, position='CO'),
        Seat(name=_HERO, stack=18000, position='BTN'),
        Seat(name='e5f6a7b8', stack=9350, position='SB'),
        Seat(name='c9d0e1f2', stack=6150, position='BB'),
    )


def test_heads_up_has_only_the_blinds() -> None:
    hand = HandText(HEADS_UP).hand()

    assert [seat.position for seat in hand.seats] == ['SB', 'BB']


def test_hand_text_reads_the_actions() -> None:
    actions = HandText(FINAL_TABLE).hand().actions

    assert actions[4:8] == (
        Action(name='e5f6a7b8', verb='sb', amount=600),
        Action(name='c9d0e1f2', verb='bb', amount=1200),
        Action(name='a1b2c3d4', verb='fold'),
        Action(name=_HERO, verb='raise', amount=16650),
    )
    assert actions[-1] == Action(name=_HERO, verb='show')


def test_actions_keep_their_street_and_all_in() -> None:
    actions = HandText(FINAL_TABLE).hand().actions

    assert actions[7] == Action(
        name=_HERO,
        verb='raise',
        amount=16650,
        street='PRE',
        to=17850,
        all_in=True,
    )
    assert actions[9].all_in


def test_actions_after_the_flop_keep_their_street() -> None:
    actions = HandText(POSTFLOP).hand().actions

    streets = [(action.street, action.verb) for action in actions[5:]]
    assert streets == [
        ('PRE', 'raise'),
        ('PRE', 'fold'),
        ('PRE', 'call'),
        ('FLOP', 'check'),
        ('FLOP', 'bet'),
        ('FLOP', 'call'),
        ('TURN', 'check'),
        ('TURN', 'bet'),
        ('TURN', 'fold'),
    ]


def test_final_table_hands_are_of_the_final_stage() -> None:
    assert HandText(FINAL_TABLE).hand().final_stage


def test_rush_hands_are_not_of_the_final_stage() -> None:
    assert not HandText(RUSH).hand().final_stage


@pytest.mark.parametrize(
    'text',
    ['', 'Tournament #1, Mystery Battle Royale $25, Hold', 'Poker Hand #X'],
)
def test_text_without_a_hand_header_is_unreadable(text: str) -> None:
    with pytest.raises(UnreadableHandError):
        HandText(text).hand()

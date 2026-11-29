"""Tests of the hand texts of GG hand histories."""

import datetime as dt

import pytest

from server.apps.histories.logic.hand_text import HandText, UnreadableHandError
from server.apps.histories.public.hands import Action, Chips, Seat
from tests.test_apps.test_histories.samples import FINAL_TABLE, HEADS_UP, RUSH


def test_hand_text_reads_the_header() -> None:
    hand = HandText(FINAL_TABLE).hand()

    assert (hand.number, hand.tournament, hand.level) == (
        'BR1000000001',
        '200000001',
        10,
    )
    assert (hand.small_blind, hand.big_blind, hand.ante) == (600, 1200, 150)
    assert hand.played_at == dt.datetime(2026, 10, 18, 20, 15, 4, tzinfo=dt.UTC)
    assert (hand.table, hand.max_seats, hand.button) == ('7', 9, 3)


def test_hand_text_reads_the_seats_with_their_positions() -> None:
    hand = HandText(FINAL_TABLE).hand()

    assert hand.seats == (
        Seat(number=1, name='a1b2c3d4', stack=12500, position='CO'),
        Seat(number=3, name='Hero', stack=18000, position='BTN'),
        Seat(number=5, name='e5f6a7b8', stack=9350, position='SB'),
        Seat(number=8, name='c9d0e1f2', stack=6150, position='BB'),
    )


def test_heads_up_has_only_the_blinds() -> None:
    hand = HandText(HEADS_UP).hand()

    assert [seat.position for seat in hand.seats] == ['SB', 'BB']


def test_hand_text_reads_the_actions_by_street() -> None:
    actions = HandText(RUSH).hand().actions

    assert actions[5] == Action(
        street='PRE',
        name='Hero',
        verb='raise',
        amount=300,
        to=600,
    )
    assert actions[-2:] == (
        Action(street='FLOP', name='Hero', verb='bet', amount=800),
        Action(street='FLOP', name='0a1b2c3d', verb='fold'),
    )


def test_hand_text_reads_all_ins_and_shown_cards() -> None:
    actions = HandText(FINAL_TABLE).hand().actions

    assert actions[7] == Action(
        street='PRE',
        name='c9d0e1f2',
        verb='call',
        amount=4800,
        all_in=True,
    )
    assert actions[8] == Action(
        street='PRE',
        name='c9d0e1f2',
        verb='show',
        cards='[9s 9c]',
    )


def test_hand_text_reads_cards_board_and_chips() -> None:
    hand = HandText(FINAL_TABLE).hand()

    assert hand.hero_cards == ('Ah', 'Kd')
    assert hand.board == ('Qd', '8d', 'Jc', '5s', 'Ac')
    assert hand.collected == (Chips(name='Hero', amount=13200),)
    assert hand.uncalled == (Chips(name='Hero', amount=11850),)
    assert hand.final_stage


def test_rush_hands_are_not_of_the_final_stage() -> None:
    assert not HandText(RUSH).hand().final_stage


@pytest.mark.parametrize(
    'text',
    ['', 'Tournament #1, Mystery Battle Royale $25, Hold', 'Poker Hand #X'],
)
def test_text_without_a_hand_header_is_unreadable(text: str) -> None:
    with pytest.raises(UnreadableHandError):
        HandText(text).hand()

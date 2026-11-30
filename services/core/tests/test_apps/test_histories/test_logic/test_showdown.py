"""Tests of the cards and the chips a hand ends with."""

from server.apps.histories.logic.hand_text import HandText
from server.apps.histories.public.hands import Chips, Shown
from tests.test_apps.test_histories.samples import FINAL_TABLE, HEADS_UP, POSTFLOP

_HERO = 'Hero'


def test_showdown_keeps_cards_board_and_winnings() -> None:
    hand = HandText(FINAL_TABLE).hand()

    assert hand.cards == ('Ah', 'Kd')
    assert hand.board == ('Qd', '8d', 'Jc', '5s', 'Ac')
    assert hand.shown == (
        Shown(name='c9d0e1f2', cards=('9s', '9c')),
        Shown(name=_HERO, cards=('Ah', 'Kd')),
    )
    assert hand.collected == (Chips(name=_HERO, amount=13200),)
    assert hand.returned == (Chips(name=_HERO, amount=11850),)


def test_hand_won_on_the_turn_has_no_river() -> None:
    hand = HandText(POSTFLOP).hand()

    assert (hand.board, hand.shown) == (('Td', '7c', '2s', '3h'), ())
    assert hand.collected == (Chips(name=_HERO, amount=600),)


def test_hand_folded_preflop_has_no_board() -> None:
    hand = HandText(HEADS_UP).hand()

    assert (hand.cards, hand.board) == (('7c', '2d'), ())
    assert hand.returned == (Chips(name='e5f6a7b8', amount=700),)


def test_hand_without_hero_dealt_has_no_cards() -> None:
    text = HEADS_UP.replace('Dealt to Hero [7c 2d]\n', '')

    assert not HandText(text).hand().cards

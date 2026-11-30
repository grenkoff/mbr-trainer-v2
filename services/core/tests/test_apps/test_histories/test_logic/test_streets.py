"""Tests of the streets of the actions of a hand."""

from typing import Final

from server.apps.histories.logic.hand_text import HandText
from tests.test_apps.test_histories.samples import FINAL_TABLE, POSTFLOP

_PREFLOP: Final = 'PRE'
_FLOP: Final = 'FLOP'
_TURN: Final = 'TURN'


def test_calls_all_in_are_marked() -> None:
    actions = HandText(FINAL_TABLE).hand().actions

    all_in = [action.name for action in actions if action.all_in]
    assert all_in == ['Hero', 'c9d0e1f2']


def test_raise_keeps_the_total_it_raises_to() -> None:
    actions = HandText(FINAL_TABLE).hand().actions

    totals = [(action.verb, action.to) for action in actions if action.to]
    assert totals == [('raise', 17850)]


def test_actions_after_the_flop_keep_their_street() -> None:
    actions = HandText(POSTFLOP).hand().actions

    streets = [(action.street, action.verb) for action in actions[5:]]
    assert streets == [
        (_PREFLOP, 'raise'),
        (_PREFLOP, 'fold'),
        (_PREFLOP, 'call'),
        (_FLOP, 'check'),
        (_FLOP, 'bet'),
        (_FLOP, 'call'),
        (_TURN, 'check'),
        (_TURN, 'bet'),
        (_TURN, 'fold'),
    ]

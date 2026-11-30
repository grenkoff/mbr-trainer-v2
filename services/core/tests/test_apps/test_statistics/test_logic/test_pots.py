"""Tests of the chips the players of a hand put in the pot."""

from typing import Final

from server.apps.statistics.logic.pots import Bet, Pot

_HERO: Final = 'Hero'
_VILLAIN: Final = 'v1'
_FLOP: Final = 'FLOP'
_RAISE: Final = 'raise'


def test_raises_count_to_their_total_by_street() -> None:
    bets = (
        Bet(_VILLAIN, 'ante', 150),
        Bet(_HERO, 'ante', 150),
        Bet(_VILLAIN, 'sb', 600),
        Bet(_HERO, 'bb', 1200),
        Bet(_VILLAIN, _RAISE, 2400, to=3600),
        Bet(_HERO, _RAISE, 4800, to=8400),
        Bet(_VILLAIN, 'call', 4800),
        Bet(_HERO, 'bet', 1000, street=_FLOP),
        Bet(_VILLAIN, _RAISE, 2000, to=3000, street=_FLOP),
        Bet(_HERO, 'fold', street=_FLOP),
    )

    put = Pot(bets, {_VILLAIN: 2000}).put()

    assert put == {_HERO: 9550, _VILLAIN: 9550}

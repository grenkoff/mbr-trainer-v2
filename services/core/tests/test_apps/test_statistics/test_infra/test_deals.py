"""Tests of the hands of histories as the results read them."""

from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.histories.logic.hand_text import HandText
from server.apps.histories.public.tournaments import Played, Summary
from server.apps.statistics.infra.deals import HistoryDeals
from tests.test_apps.test_histories.samples import FINAL_TABLE, RUSH

_HERO: Final = 'Hero'
_CALLER: Final = 'c9d0e1f2'
_NUMBER: Final = '1'
_SUMMARY: Final = Summary(
    tournament=_NUMBER,
    buyin=Decimal(25),
    prize_part=Decimal('12.5'),
    rake=Decimal(2),
    bounty_part=Decimal('10.5'),
    place=2,
    received=Decimal(80),
)


@final
@attrs.define(slots=True, frozen=True)
class _Kept:
    """Tournament of a Rush hand and a final-table all-in."""

    def played(self) -> tuple[Played, ...]:
        """Returns the tournament."""
        return self.tournament('1')

    def tournament(self, number: str) -> tuple[Played, ...]:
        """Returns the tournament with its two hands."""
        hands = (HandText(RUSH).hand(), HandText(FINAL_TABLE).hand())
        return (Played(number, (_SUMMARY,), hands),)


def test_hands_tell_chips_put_in_and_cards_shown() -> None:
    dealt = HistoryDeals(_Kept()).dealt('1')

    assert [one.final for one in dealt] == [False, True]
    deal = dealt[-1].deal
    assert deal.put == {'a1b2c3d4': 150, _HERO: 6150, 'e5f6a7b8': 750, _CALLER: 6150}
    assert (deal.live, deal.last) == ((_HERO, _CALLER), 'PRE')
    assert deal.shown == {_HERO: ('Ah', 'Kd'), _CALLER: ('9s', '9c')}
    assert deal.collected == {_HERO: 13200}


def test_bounties_are_read_from_the_summary() -> None:
    assert HistoryDeals(_Kept()).bounties(_NUMBER) == (0.2,)

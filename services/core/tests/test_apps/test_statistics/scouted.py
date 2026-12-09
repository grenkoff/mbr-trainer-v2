"""A tournament of October summed up: its finish, a villain who called, a shove."""

import datetime as dt
from decimal import Decimal
from typing import Final

from server.apps.statistics.logic.decisions import Choice, Scored
from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.scouting import Digest, Scouted
from server.apps.statistics.logic.showing import Showing
from server.apps.statistics.logic.stages import Preflop
from tests.test_apps.test_statistics import moves

OCTOBER: Final = dt.datetime(2026, 10, 18, 19, tzinfo=dt.UTC)
TWENTY_FIVE: Final = Decimal(25)
NUMBER: Final = '200000003'
FINISH: Final = Finish(
    tournament=NUMBER,
    started=OCTOBER,
    buyin=TWENTY_FIVE,
    place=1,
    received=Decimal('102.50'),
    final=True,
)
_EVEN: Final = tuple(0.5 for _ in range(169))
_SHOVED: Final = moves.hero(moves.RAISE, all_in=True)
_CALLED: Final = (_SHOVED, moves.villain(moves.CALL))
VILLAIN: Final = Seen(
    final=True,
    position='BB',
    depth=7,
    moves=_CALLED,
    player='v1',
    cards=('9s', '9c'),
)
RIVAL: Final = Scored(
    hand='BR1',
    played_at=OCTOBER,
    players=6,
    position='BTN',
    kind='open',
    depth=9,
    answer='play',
    cards=('Ah', 'Kh'),
    choice=Choice((0,), _EVEN, _EVEN, 0.25),
)
SCOUTED: Final = Scouted(
    started=OCTOBER,
    buyin=(TWENTY_FIVE,),
    theirs=Preflop((VILLAIN,)).pooled(),
    mine=Preflop((moves.hand(moves.hero(moves.RAISE)),)).pooled(),
    rivals=Rivals((RIVAL,)).pooled(),
    shown=Showing((VILLAIN,)).pooled(),
    number=NUMBER,
    finish=(FINISH,),
)
DIGEST: Final = Digest(scouted=(SCOUTED,), decisions=(RIVAL,))

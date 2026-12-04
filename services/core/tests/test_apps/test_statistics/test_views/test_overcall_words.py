"""Tests of the words the pages of decisions give to overcalls."""

import datetime as dt
from typing import Final

from server.apps.statistics.logic.decisions import PLAY, Choice, Scored
from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.showing import Showing, Sight
from server.apps.statistics.logic.tournaments import Opponents
from server.apps.statistics.views.errors import Shown
from server.apps.statistics.views.mistakes import MistakesForm
from server.apps.statistics.views.rivalry import Rivalry

_HALF: Final = tuple(0.5 for _ in range(169))
_OVERCALL: Final = Scored(
    'BR1',
    dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC),
    3,
    'BB',
    'overcall',
    15,
    PLAY,
    ('Ah', 'Kh'),
    Choice((0, 1, 2), _HALF, _HALF, 0.25),
)


def test_mistake_row_names_an_overcall() -> None:
    row = Shown(_OVERCALL).row()

    assert (row['kind'], row['answer']) == ('оверколл', 'оверколл')


def test_mistakes_are_filtered_by_overcalls() -> None:
    assert MistakesForm({'kind': 'overcall'}).is_valid()


def test_opponents_tally_overcalls_apart() -> None:
    opponents = Opponents((), (), Rivals((_OVERCALL,)), Showing(()), ())

    facts = Rivalry(opponents, Sight(final=True, kind='call')).facts()

    assert str(facts['positions']).count('Оверколл') == 2

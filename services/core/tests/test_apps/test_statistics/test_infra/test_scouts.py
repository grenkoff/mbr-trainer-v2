"""Tests of a tournament summed up through the facades of histories and library."""

from typing import Final

import pytest

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.statistics.infra.scouts import HistoryDigests
from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.showing import Showing, Sight
from tests.test_apps.test_statistics.solved import HAND, solve_shove

_CALLS: Final = Sight(final=True, kind='call')


@pytest.fixture
def solved(db: None) -> None:
    """Uploads the hands of a tournament and solves its final-table shove."""
    solve_shove()


def _totals(rivals: Rivals) -> dict[str, int]:
    """Returns how many decisions the opponents made of each kind."""
    lines = rivals.positions()
    return {line.kind: line.tally.decisions for line in lines if line.label == 'Все'}


@pytest.mark.usefixtures('solved')
def test_tournament_is_summed_up_through_facades() -> None:
    digest = HistoryDigests(StoredTournaments(), StoredSolutions()).digest('200000001')

    shove = digest.decisions[0]
    scouted = digest.scouted[0]
    assert [one.hand for one in digest.decisions] == [HAND]
    assert (shove.position, shove.kind, shove.label(), shove.loss()) == (
        'BTN',
        'open',
        'AKo',
        0,
    )
    assert _totals(Rivals(scouted.rivals)) == {'open': 1, 'call': 2}
    assert sum(Showing(scouted.shown).counts(_CALLS)) == 1

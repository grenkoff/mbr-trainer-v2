"""Tests of the opponents read from histories and library and of their page."""

import pytest

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.statistics.infra.tournaments import RivalTournaments
from tests.test_apps.test_statistics.solved import solve_shove


@pytest.fixture
def solved(db: None) -> None:
    """Uploads the hands of a tournament and solves its final-table hand."""
    solve_shove()


@pytest.mark.usefixtures('solved')
def test_opponents_are_seen_and_scored() -> None:
    played = RivalTournaments(StoredTournaments(), StoredSolutions()).played()

    shown = [seen.showed() for one in played for seen in one.others if seen.cards]
    rivals = [one for tournament in played for one in tournament.rivals]
    told = sorted((one.kind, one.answer, one.cards) for one in rivals)
    assert shown == [('call',)]
    assert told == [
        ('call', 'fold', ()),
        ('call', 'play', ('9s', '9c')),
        ('open', 'fold', ()),
    ]

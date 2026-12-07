"""Tests of the tournaments that wait to be charted after an upload."""

from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.public.events import HistoriesImported
from server.apps.statistics.infra.arrivals import StaleCharts
from server.apps.statistics.infra.charts import StoredCharts
from server.common.outbox.relay import Envelope


@pytest.mark.django_db
def test_imported_tournament_waits_until_charted() -> None:
    fact = HistoriesImported(id=uuid7(), tournaments=('200000001',), setups=())
    StaleCharts().receive(Envelope(fact.id, msgspec.to_builtins(fact)))
    waiting = (StoredCharts().stale(), StoredCharts().waiting())
    StoredCharts().keep('200000001', ())

    assert waiting == (('200000001',), 1)
    assert (StoredCharts().stale(), StoredCharts().waiting()) == ((), 0)

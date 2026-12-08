"""Tests of the queries the pages of the statistics run."""

import pytest
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from tests.test_apps.test_statistics.solved import solve_shove, summed_up


@pytest.fixture
def solved(db: None) -> None:
    """Uploads the hands of a tournament and solves its final-table hand."""
    solve_shove()
    summed_up()


@pytest.mark.usefixtures('solved')
@pytest.mark.parametrize('page', ['statistics:stats', 'statistics:opponents'])
def test_page_runs_no_query_twice(client: Client, page: str) -> None:
    with CaptureQueriesContext(connection) as captured:
        client.get(reverse(page), {'last': '2026-12-31'})
        sql = [query['sql'] for query in captured.captured_queries]

    assert len(sql) == len(set(sql))

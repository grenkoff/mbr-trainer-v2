"""Tests of the files the report of calls inside transactions leaves alone."""

from pathlib import Path

from scripts.transactions import TransactionReport


def test_skips_files_that_open_no_transaction() -> None:
    report = TransactionReport(Path('a.py'), 'import nats\nnats.connect(')

    assert not list(report.problems())

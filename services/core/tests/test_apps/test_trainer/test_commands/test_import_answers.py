"""Tests of the command that imports the answers of the old trainer."""

import datetime as dt
import io
import json
from pathlib import Path
from typing import Final

import pytest
from django.core.management import call_command

from server.apps.trainer.infra.answers import StoredAnswers
from server.apps.trainer.logic.answers import Record

_MOMENT: Final = 1_794_248_520_000
_GAIN: Final = 40 * (1 - 1 / (1 + 10**-0.05))


def _line(seconds: int, cost: float) -> str:
    """Returns an answer of the old trainer, as its export holds it."""
    return json.dumps({
        'ts': _MOMENT + seconds * 1000,
        'gap': 0.03,
        'cost': cost,
        'hand': 'J7o',
        'kind': 'open',
        'model': 'hrc',
        'rating': 1,
        'stacks': 'random',
        'correct': not cost,
        'players': 4,
        'position': 'CO',
        'overcalls': False,
        'difficulty': 'natural',
    })


def _live() -> Record:
    """Returns an answer given on the new trainer a minute after the old ones."""
    later = dt.datetime.fromtimestamp((_MOMENT + 60_000) / 1000, tz=dt.UTC)
    return Record(
        answered_at=later,
        players=4,
        position='BTN',
        kind='open',
        difficulty='medium',
        model='bounty',
        hand='A2o',
        correct=True,
        cost=0,
        gap=0.03,
    )


def _imported(path: Path) -> str:
    """Runs the command on the file and returns what it printed."""
    printed = io.StringIO()
    call_command('import_answers', str(path), stdout=printed)
    return printed.getvalue()


@pytest.mark.django_db
def test_import_adds_answers_and_rates_them(tmp_path: Path) -> None:
    export = tmp_path / 'answers.jsonl'
    lines = (_line(0, 0), _line(5, 0.03), '')
    export.write_text('\n'.join(lines), encoding='utf-8')

    printed = _imported(export)

    assert 'ответов добавлено: 2, уже были: 0' in printed
    standing = StoredAnswers().standing(4)
    assert standing.rating == pytest.approx(1520 - 40 + _GAIN)
    assert standing.games == 2


@pytest.mark.django_db
def test_import_skips_known_answers_and_rerates(tmp_path: Path) -> None:
    export = tmp_path / 'answers.jsonl'
    lines = (_line(0, 0), _line(5, 0))
    export.write_text('\n'.join(lines), encoding='utf-8')
    StoredAnswers().keep(_live(), 1520)
    _imported(export)

    printed = _imported(export)

    assert 'ответов добавлено: 0, уже были: 2' in printed
    standing = StoredAnswers().standing(4)
    assert standing.games == 3
    assert standing.rating > 1520 + _GAIN

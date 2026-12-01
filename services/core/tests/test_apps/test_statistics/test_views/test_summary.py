"""Tests of the decisions against HRC summed up for the page."""

from typing import Final

import attrs

from server.apps.statistics.logic.stages import bucket
from server.apps.statistics.logic.verdicts import Verdicts
from server.apps.statistics.views.summary import Summary
from tests.test_apps.test_statistics.decisions import SCORED, choice

_PLAYED: Final = attrs.evolve(SCORED, position='BTN', answer='play', choice=choice(3))
_ALL: Final = '100%'
_HALF: Final = ('2', '50%', '0.10', '50.0', '50%', _ALL)


def test_decisions_are_worded_for_the_page() -> None:
    summary = Summary(Verdicts((SCORED, _PLAYED)))

    assert summary.facts() == {
        'overall': ['Все', *_HALF],
        'positions': [
            ['CO', '1', _ALL, '0.10', '100.0', '0%', _ALL],
            ['BTN', '1', '0%', '0.00', '0.0', _ALL, _ALL],
        ],
        'stacks': [[bucket(10), *_HALF]],
    }


def test_no_decision_is_worded_as_nothing() -> None:
    assert Summary(Verdicts(())).facts() == {}

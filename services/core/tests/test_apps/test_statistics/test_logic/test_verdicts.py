"""Tests of the decisions against HRC summed up."""

from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.mistakes import Query
from server.apps.statistics.logic.stages import bucket
from server.apps.statistics.logic.usecases.show_mistakes import ShowMistakes
from server.apps.statistics.logic.verdicts import Tally, Verdicts
from tests.test_apps.test_statistics.decisions import SCORED, choice

_PLAYED: Final = attrs.evolve(
    SCORED,
    position='BTN',
    depth=4,
    answer='play',
    choice=choice(3),
)
_FOLDED: Final = attrs.evolve(SCORED, depth=4, choice=choice(3.6))
_DECISIONS: Final = (SCORED, _PLAYED, _FOLDED)
_VERDICTS: Final = Verdicts(_DECISIONS)
_LOSS: Final = SCORED.loss()


@final
@attrs.define(slots=True, frozen=True)
class _Scored:
    """Decisions scored before."""

    decisions: tuple[Scored, ...]

    def scored(self) -> tuple[Scored, ...]:
        """Returns the decisions."""
        return self.decisions


def test_decisions_are_summed_up() -> None:
    assert _VERDICTS.total() == Tally(3, 1, _LOSS, 1, 2)


def test_decisions_are_summed_up_by_position() -> None:
    assert _VERDICTS.positions() == (
        ('CO', Tally(2, 1, _LOSS, 0, 1)),
        ('BTN', Tally(1, 0, 0, 1, 1)),
    )


def test_decisions_are_summed_up_by_stack() -> None:
    assert _VERDICTS.stacks() == (
        (bucket(4), Tally(2, 0, 0, 1, 1)),
        (bucket(10), Tally(1, 1, _LOSS, 0, 1)),
    )


def test_mistakes_sum_up_every_decision() -> None:
    sheet = ShowMistakes(_Scored(_DECISIONS))(Query())

    assert sheet.total == 1
    assert sheet.verdicts.total().decisions == 3

"""Tests of the preflop counts summed by stage, position and stack."""

from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.stages import Preflop
from tests.test_apps.test_statistics import moves


def _seen(*, final: bool, position: str, depth: float) -> Seen:
    """Returns a hand Hero raised first in."""
    return Seen(final=final, position=position, depth=depth, moves=(moves.hero(moves.RAISE),))


def test_counts_group_by_stage_position_and_stack() -> None:
    seen = (
        _seen(final=True, position='BB', depth=35),
        _seen(final=False, position='CO', depth=10),
        _seen(final=False, position='SB', depth=5),
        _seen(final=False, position='CO', depth=4.9),
    )

    rush, final = Preflop(seen).stages()

    assert (rush.name, rush.total[moves.HANDS], rush.total[moves.RFI]) == ('Rush', 3, 3)
    assert [(name, counts[moves.HANDS]) for name, counts in rush.positions] == [
        ('CO', 2),
        ('SB', 1),
    ]
    assert [name for name, _ in rush.stacks] == ['0-5bb', '5-8bb', '8-12bb']
    assert (final.name, [name for name, _ in final.stacks]) == ('Финальный стол', ['30+bb'])


def test_stage_without_hands_is_left_out() -> None:
    stages = Preflop((_seen(final=False, position='BTN', depth=20),)).stages()

    assert [stage.name for stage in stages] == ['Rush']
    assert stages[0].stacks[0][0] == '20-30bb'

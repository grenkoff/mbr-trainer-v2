"""Tests of the preflop counts summed by stage, position and stack."""

from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.stages import Preflop
from tests.test_apps.test_statistics import moves

_CUTOFF = 'CO'


def _seen(*, final: bool, position: str, depth: float) -> Seen:
    """Returns a hand Hero raised first in."""
    raised = (moves.hero(moves.RAISE),)
    return Seen(final=final, position=position, depth=depth, moves=raised)


def test_counts_group_by_stage_and_position() -> None:
    seen = (
        _seen(final=True, position='BB', depth=35),
        _seen(final=False, position=_CUTOFF, depth=10),
        _seen(final=False, position='SB', depth=5),
        _seen(final=False, position=_CUTOFF, depth=4.9),
    )

    rush, final = Preflop(seen).stages()

    assert (rush.name, final.name) == ('Rush', 'Финальный стол')
    assert rush.total[moves.HANDS] == 3
    assert rush.total[moves.RFI] == 3
    assert [name for name, _ in rush.positions] == [_CUTOFF, 'SB']
    assert rush.positions[0][1][moves.HANDS] == 2


def test_counts_group_by_stack() -> None:
    seen = (
        _seen(final=False, position='SB', depth=5),
        _seen(final=False, position=_CUTOFF, depth=4.9),
        _seen(final=False, position=_CUTOFF, depth=35),
    )

    stacks = Preflop(seen).stages()[0].stacks

    assert [name for name, _ in stacks] == ['0-5bb', '5-8bb', '30+bb']


def test_stage_without_hands_is_left_out() -> None:
    seen = (_seen(final=False, position='BTN', depth=20),)

    stages = Preflop(seen).stages()

    assert [stage.name for stage in stages] == ['Rush']
    assert stages[0].stacks[0][0] == '20-30bb'


def test_counts_add_up_without_zeros() -> None:
    seen = (
        _seen(final=False, position=_CUTOFF, depth=6),
        moves.hand(moves.hero(moves.FOLD)),
    )

    rush = Preflop(seen).stages()[0]

    raised = dict.fromkeys(
        (moves.HANDS, moves.VPIP, moves.PFR, moves.RFI_OPP, moves.RFI),
        1,
    )
    assert dict(rush.total) == {**raised, moves.HANDS: 2, moves.RFI_OPP: 2}
    assert dict(rush.positions) == {_CUTOFF: rush.total}
    assert {name: dict(counts) for name, counts in rush.stacks} == {
        '5-8bb': raised,
        '12-15bb': {moves.HANDS: 1, moves.RFI_OPP: 1},
    }


def test_unknown_position_counts_in_total_only() -> None:
    seen = (_seen(final=False, position='', depth=6),)

    rush = Preflop(seen).stages()[0]

    assert rush.total[moves.HANDS] == 1
    assert rush.positions == ()


def test_pools_count_as_the_hands_in_them() -> None:
    seen = (
        _seen(final=True, position='BB', depth=35),
        _seen(final=False, position=_CUTOFF, depth=10),
        _seen(final=False, position=_CUTOFF, depth=11),
        _seen(final=False, position='', depth=6),
        moves.hand(moves.hero(moves.FOLD)),
    )

    pools = Preflop(seen).pooled()

    assert len(pools) == 4
    assert Preflop(pools).stages() == Preflop(seen).stages()

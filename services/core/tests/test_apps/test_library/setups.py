"""Set-ups queued in the tables of library for tests."""

from server.apps.library.models import Setup, SolveJob


def queued(
    hand: str,
    stacks: tuple[int, ...],
    variant: str = 'hrc-nooc',
) -> SolveJob:
    """Queues a set-up of the hand at blinds 600/1200 with an ante of 150."""
    setup = Setup.objects.create(
        hand=hand,
        tournament='200000001',
        players=len(stacks),
        level=10,
        small_blind=600,
        big_blind=1200,
        ante=150,
        stacks=list(stacks),
        forced=False,
    )
    return SolveJob.objects.create(setup=setup, variant=variant)

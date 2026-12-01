"""Facts of uploads of histories, as subscribers receive them."""

from uuid import uuid7

import msgspec

from server.apps.histories.public.events import HistoriesImported
from server.apps.histories.public.setups import Setup
from server.common.outbox.relay import Envelope


def imported(
    *hands: str,
    stacks: tuple[int, ...] = (12000, 8000, 7000),
    forced: bool = False,
) -> Envelope:
    """Returns the fact of an upload that brought set-ups of the hands."""
    fact = HistoriesImported(
        id=uuid7(),
        tournaments=('200000001',),
        setups=tuple(
            Setup(
                hand=hand,
                tournament='200000001',
                level=10,
                small_blind=600,
                big_blind=1200,
                ante=150,
                stacks=stacks,
                forced=forced,
            )
            for hand in hands
        ),
    )
    return Envelope(fact.id, msgspec.to_builtins(fact))

"""Tests of the stacks of the final tables kept from the histories."""

from collections.abc import Sequence
from typing import Final, final

import attrs
import pytest

from server.apps.trainer.logic.history import HistoryStacks
from server.apps.trainer.logic.stacks import Table, UnfitStacksError

_HEROES: Final = (4000, 5000, 20000, 21000)
_TABLES: Final = tuple(
    Table(10, 500, 1000, 200, (hero, 9000, 9000)) for hero in _HEROES
)


@final
@attrs.define(slots=True)
class _Kept:
    """Set-ups that give the tables written down and the first option asked."""

    tables_kept: tuple[Table, ...]
    asked: list[object] = attrs.Factory(list)

    def tables(self, players: int) -> tuple[Table, ...]:
        """Writes the players down and returns the tables kept."""
        self.asked.append(players)
        return self.tables_kept

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Writes the options down and takes the first."""
        self.asked.append(tuple(options))
        return options[0]


def test_hero_sits_only_within_the_bounds() -> None:
    kept = _Kept(_TABLES)

    table = HistoryStacks(kept, kept).deal(3, 0, (5, 20))

    assert table == _TABLES[1]
    assert kept.asked == [3, _TABLES[1:3]]


def test_no_table_within_the_bounds_is_refused() -> None:
    kept = _Kept(_TABLES)

    with pytest.raises(UnfitStacksError):
        HistoryStacks(kept, kept).deal(3, 1, (5, 20))

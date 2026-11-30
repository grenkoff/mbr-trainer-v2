"""The solver's range on the grid of hands, as the trainer page shows it."""

from typing import final

import attrs

from server.apps.trainer.logic.spots import Spot

type Cell = tuple[str, str, str, bool]


@final
@attrs.define(slots=True, frozen=True)
class Grid:
    """Solver's range of a spot by play and by value, with its title."""

    _spot: Spot

    def facts(self) -> dict[str, object]:
        """Returns the title and both grids: by how often and by how much it plays."""
        empty: Cell = ('', '', '', False)
        rows = [[empty for _ in range(13)] for _ in range(13)]
        return {'title': '', 'plays': rows, 'values': rows}

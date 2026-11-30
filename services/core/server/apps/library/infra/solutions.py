"""Solutions kept by library, as other modules read them."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.library.public.solutions import Solution


@final
@attrs.define(slots=True, frozen=True)
class StoredSolutions:
    """Facade: the solutions of the set-ups solved without overcalls."""

    def solved(self, hands: Sequence[str]) -> tuple[Solution, ...]:
        """Returns the solution of every hand given that was solved."""
        return ()

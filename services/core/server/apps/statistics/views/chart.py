"""Curves drawn as lines in one box, each named with its last value."""

from collections.abc import Sequence
from typing import final

import attrs

from server.apps.statistics.logic.yields import Curve


@final
@attrs.define(slots=True, frozen=True)
class Chart:
    """Curves scaled to one box with the zero line, as the page draws them."""

    _names: Sequence[str]
    _curves: Sequence[Curve]
    _shape: str

    def facts(self) -> dict[str, object]:
        """Returns the zero line and every line with its name, or nothing."""
        return {}

"""The 169 classes of starting hands on the grid of 13 by 13."""

from typing import Final, final

import attrs

CLASSES: Final = 169


@final
@attrs.define(slots=True, frozen=True)
class Hand:
    """Class of starting hands: pairs on the diagonal, suited above it, offsuit below."""

    index: int

    def label(self) -> str:
        """Returns the label of the class, such as `AKs`."""
        return ''

    def combos(self) -> tuple[str, ...]:
        """Returns every combo of the class as two cards, such as `As Ks`."""
        return ()

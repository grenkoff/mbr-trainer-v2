"""Positions of the players of a hand."""

from typing import Final, final

import attrs

_LABELS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO')
_HEADS_UP: Final = 2

type Labelled = tuple[tuple[str, str], ...]


@final
@attrs.define(slots=True, frozen=True)
class Positions:
    """Positions of a hand, found from the button and the blinds posted."""

    _seats: tuple[tuple[int, str], ...]
    _button: int
    _small: str
    _big: str

    def named(self) -> dict[str, str]:
        """Returns the position of every player by name."""
        names = self._around()
        if len(names) == _HEADS_UP:
            return {name: 'BB' if name == self._big else 'SB' for name in names}
        button = dict(self._seats).get(self._button, '')
        labelled = (
            *self._others(names, button),
            (button, 'BTN'),
            (self._small, 'SB'),
            (self._big, 'BB'),
        )
        return {name: label for name, label in labelled if name}

    def _others(self, names: list[str], button: str) -> Labelled:
        """Returns the players before the button with their labels."""
        others = [
            name for name in names if name not in {self._small, self._big, button}
        ]
        labels = _LABELS[len(_LABELS) - len(others) :]
        return tuple(zip(others, labels, strict=True))

    def _around(self) -> list[str]:
        """Returns the names from the seat after the button around the table."""
        ordered = sorted(self._seats)
        start = self._after_button(ordered)
        turned = ordered[start:] + ordered[:start]
        return [name for _, name in turned]

    def _after_button(self, ordered: list[tuple[int, str]]) -> int:
        """Returns the index of the first seat after the button, or the first."""
        return next(
            (index for index, seat in enumerate(ordered) if seat[0] > self._button),
            0,
        )

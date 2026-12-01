"""Curves drawn as lines in one box, each named with its last value."""

from collections.abc import Sequence
from functools import partial
from itertools import starmap
from typing import Final, final

import attrs

from server.apps.statistics.logic.yields import Curve

_WIDTH: Final = 100
_HEIGHT: Final = 40
_COLOURS: Final = (
    ('stroke-ink', 'text-ink'),
    ('stroke-accent', 'text-accent'),
    ('stroke-danger', 'text-danger'),
    ('stroke-ink-muted', 'text-ink-muted'),
)


@final
@attrs.define(slots=True, frozen=True)
class Box:
    """Height of the box between the highest and the lowest value drawn."""

    _high: float
    _span: float

    def top(self, amount: float) -> str:
        """Returns how far down the box an amount is drawn."""
        return format(_HEIGHT * (self._high - amount) / self._span, 'g')

    def points(self, curve: Curve) -> str:
        """Returns the points of a curve spread over the width of the box."""
        point = partial(self._point, len(curve) - 1)
        return ' '.join(starmap(point, enumerate(curve)))

    def _point(self, steps: int, index: int, amount: float) -> str:
        """Returns a point of a curve at a step of the width."""
        left = format(index * _WIDTH / steps, 'g')
        return f'{left},{self.top(amount)}'


@final
@attrs.define(slots=True, frozen=True)
class Chart:
    """Curves scaled to one box with the zero line, as the page draws them."""

    _names: Sequence[str]
    _curves: Sequence[Curve]
    _shape: str

    def facts(self) -> dict[str, object]:
        """Returns the zero line and every line with its name, or nothing."""
        if not self._curves:
            return {}
        drawn = zip(self._names, self._curves, _COLOURS, strict=False)
        lines = list(starmap(self._line, drawn))
        return {'zero': self._box().top(0), 'lines': lines}

    def _box(self) -> Box:
        """Returns the box that holds every value and zero."""
        amounts = [amount for curve in self._curves for amount in curve]
        low = min(0, *amounts)
        high = max(0, *amounts)
        return Box(high, (high - low) or 1)

    def _line(
        self,
        name: str,
        curve: Curve,
        colours: tuple[str, str],
    ) -> tuple[str, ...]:
        """Returns a line with its name, last value, points and colours."""
        stroke, swatch = colours
        last = format(curve[-1], self._shape)
        return (name, last, self._box().points(curve), stroke, swatch)

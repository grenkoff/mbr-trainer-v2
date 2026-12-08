"""Hands the opponents showed after calling a shove or open-shoving, on the grid."""

import itertools
from collections import Counter, defaultdict
from collections.abc import Sequence
from typing import Final, Protocol, final

import attrs

from server.apps.statistics.logic.classes import CLASSES
from server.apps.statistics.logic.mistakes import ANY
from server.apps.statistics.logic.stages import bucket

type Key = tuple[bool, str, str]

_KINDS: Final = ('call', 'shove')


@final
@attrs.define(slots=True, frozen=True)
class Sight:
    """Shown hands to count: of the final table or the Rush, of a kind, of a stack."""

    final: bool
    kind: str
    depth: str = ANY

    def keeps(self, depth: float) -> bool:
        """Tells whether a stack in bb is the one of the sight, or any is."""
        return self.depth in {ANY, bucket(depth)}


class Shows(Protocol):
    """Hands of a stage and a stack, shown after a line."""

    @property
    def final(self) -> bool:
        """Tells whether the hands are of the final table."""

    @property
    def depth(self) -> float:
        """Returns the stack of the hands in bb."""

    def classes(self, kind: str) -> Counter[int]:
        """Returns how many times each class was shown after a line of a kind."""


@final
@attrs.define(slots=True, frozen=True)
class Shown:
    """Hands of one stage, kind and bucket of stacks, shown, counted together."""

    final: bool
    kind: str
    depth: float
    held: Counter[int]

    def classes(self, kind: str) -> Counter[int]:
        """Returns the classes shown after a line of a kind, if it is the pile's."""
        return self.held if kind == self.kind else Counter()


@final
@attrs.define(slots=True, frozen=True)
class Showing:
    """Hands of the opponents, counted by the class they showed."""

    _seen: Sequence[Shows]

    def pooled(self) -> tuple[Shown, ...]:
        """Returns the hands shown counted together by stage, kind and bucket."""
        firsts: dict[Key, Shown] = {}
        held: defaultdict[Key, Counter[int]] = defaultdict(Counter)
        for pile in itertools.starmap(_pile, itertools.product(self._seen, _KINDS)):
            key = (pile.final, pile.kind, bucket(pile.depth))
            firsts.setdefault(key, pile)
            held[key].update(pile.held)
        return tuple(
            attrs.evolve(first, held=held[key])
            for key, first in firsts.items()
            if held[key]
        )

    def counts(self, sight: Sight) -> tuple[int, ...]:
        """Returns how many times each of the 169 classes was shown in a sight."""
        shown: Counter[int] = Counter()
        for one in self._seen:
            if one.final is sight.final and sight.keeps(one.depth):
                shown.update(one.classes(sight.kind))
        return tuple(shown[index] for index in CLASSES)


def _pile(one: Shows, kind: str) -> Shown:
    """Returns the hand of one seat shown after a line of a kind, as a pile."""
    return Shown(one.final, kind, one.depth, one.classes(kind))

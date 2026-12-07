"""Push/fold decisions of every player of a hand, charted with chip EV."""

import itertools
import operator
from decimal import Decimal
from typing import final

import attrs

from server.apps.statistics.logic.decisions import FOLD, Plan, Scored, Table
from server.apps.statistics.logic.preflop import HERO
from server.apps.statistics.logic.scoring import DEEPEST, Scoring
from server.apps.statistics.logic.stages import POSITIONS

type Holes = tuple[tuple[str, tuple[str, ...]], ...]


@final
@attrs.define(slots=True, frozen=True)
class Deal:
    """Hand as the leaks chart it: stage, buy-in, blinds, table, cards of players."""

    tournament: str
    final: bool
    buyin: Decimal
    small_blind: int
    ante: int
    table: Table
    cards: Holes

    def due(self) -> bool:
        """Tells whether a stack is short enough for push/fold, so worth solving."""
        shortest = min(stack for _, stack in self.table.seats)
        return shortest <= DEEPEST * self.table.big_blind

    def seated(self) -> tuple[tuple[str, Table], ...]:
        """Returns every player with the table as the player sees it, cards known."""
        known = dict(self.cards)
        return tuple(
            (name, attrs.evolve(self.table, cards=known.get(name, ())))
            for name, _ in self.table.seats
        )

    def position(self, name: str) -> str:
        """Returns the position of a player at the table."""
        names = [seated for seated, _ in self.table.seats]
        return POSITIONS[-len(names) :][names.index(name)]

    def leader(self) -> str:
        """Returns the position of the biggest stack, the first in preflop order."""
        name, _ = max(self.table.seats, key=operator.itemgetter(1))
        return self.position(name)


@final
@attrs.define(slots=True, frozen=True)
class Spot:
    """Push/fold decision of a player: its situation, answer and chip EV lost in bb."""

    hand: str
    tournament: str
    final: bool
    buyin: Decimal
    hero: bool
    players: int
    position: str
    leader: str
    kind: str
    versus: str
    depth: float
    answer: str
    best: str
    cards: str
    share: float
    loss: float


@final
@attrs.define(slots=True, frozen=True)
class Charted:
    """Hand whose push/fold decisions are read against its chip EV solution."""

    _deal: Deal
    _plans: tuple[Plan, ...]

    def spots(self) -> tuple[Spot, ...]:
        """Returns the decision of every player facing push/fold at 20 bb or less."""
        return tuple(spot for plan in self._plans for spot in self._planned(plan))

    def _planned(self, plan: Plan) -> tuple[Spot, ...]:
        """Returns the decisions of every player against one solution."""
        return tuple(
            self._spot(name, scored)
            for name, table in self._deal.seated()
            for scored in Scoring(table, plan, player=name).scored()
        )

    def _spot(self, name: str, scored: Scored) -> Spot:
        """Returns the decision of a player with its situation and its loss."""
        deal = self._deal
        known = bool(scored.cards)
        return Spot(
            hand=scored.hand,
            tournament=deal.tournament,
            final=deal.final,
            buyin=deal.buyin,
            hero=name == HERO,
            players=scored.players,
            position=scored.position,
            leader=deal.leader(),
            kind=scored.kind,
            versus=self._versus(name),
            depth=scored.depth,
            answer=scored.answer,
            best=scored.best() if known else '',
            cards=scored.label() if known else '',
            share=scored.share(),
            loss=scored.loss() if scored.judged() else 0,
        )

    def _versus(self, name: str) -> str:
        """Returns the position of the shover a player faces, or nothing to open."""
        before = itertools.takewhile(
            lambda move: move.name != name,
            self._deal.table.moves,
        )
        shovers = [move.name for move in before if move.verb != FOLD]
        return self._deal.position(shovers[0]) if shovers else ''

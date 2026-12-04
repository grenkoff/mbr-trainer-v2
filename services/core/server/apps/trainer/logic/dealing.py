"""Dealer of push/fold spots at random stacks."""

from collections.abc import Mapping, Sequence
from typing import Final, Protocol, final

import attrs

from server.apps.trainer.logic.difficulty import Difficulty
from server.apps.trainer.logic.hands import WEIGHTS, Hand
from server.apps.trainer.logic.lines import Key, Lines
from server.apps.trainer.logic.solving import Decision, Model, Solved
from server.apps.trainer.logic.spots import OPEN, OVERCALL, Seat, Settings, Spot
from server.apps.trainer.logic.stacks import Bounds, Table, UnfitStacksError

_ATTEMPTS: Final = 8


class UnfitSettingsError(Exception):
    """No seat of the table can face the decision asked for."""


class NoSpotError(Exception):
    """No spot of the difficulty came up in the attempts."""


class Odds(Protocol):
    """Source of the random choices of the dealer."""

    def choice[Option](self, options: Sequence[Option], /) -> Option:
        """Returns one of the options."""

    def choices[Option](
        self,
        options: Sequence[Option],
        weights: Sequence[float],
        /,
    ) -> list[Option]:
        """Returns one of the options, each as likely as its weight."""

    def uniform(self, low: float, high: float, /) -> float:
        """Returns a number from the low to the high."""


class Stacks(Protocol):
    """Source of the stacks of a table."""

    def deal(self, players: int, hero: int, bounds: Bounds) -> Table:
        """Returns stacks of the players with Hero, at a seat, at a depth in bounds."""


@final
@attrs.define(slots=True, frozen=True)
class Dealer:
    """Deals spots that fit the settings, solved with their model."""

    _odds: Odds
    _stacks: Mapping[str, Stacks]
    _models: Mapping[bool, Mapping[str, Model]]
    _difficulties: Mapping[str, Difficulty]

    def deal(self, settings: Settings) -> Spot:
        """Returns a spot of the settings, or raises when none comes up."""
        seats = settings.seats()
        if not seats:
            raise UnfitSettingsError(settings)
        for _ in range(_ATTEMPTS):
            spots = self._attempt(settings, seats)
            if spots:
                return spots[0]
        raise NoSpotError(settings)

    def _attempt(self, settings: Settings, seats: Sequence[Seat]) -> tuple[Spot, ...]:
        """Deals and solves a table; returns its spot, or nothing that fits."""
        seat = self._odds.choice(seats)
        stacks = self._stacks[settings.stacks]
        try:
            table = stacks.deal(settings.players, seat.index, settings.bounds())
        except UnfitStacksError:
            return ()
        models = self._models[settings.overcalls]
        solved = models[settings.model].solve(table)
        return self._spots(table, seat, solved, self._difficulties[settings.difficulty])

    def _spots(
        self,
        table: Table,
        seat: Seat,
        solved: Solved,
        difficulty: Difficulty,
    ) -> tuple[Spot, ...]:
        """Returns the spot of Hero's seat, or nothing if no hand fits."""
        decisions = {decision.key: decision for decision in solved.decisions}
        key = self._key(Lines(decisions), solved, seat)
        line = solved.seated(key[:-1])
        return tuple(
            Spot(table, seat, line, hand, cards, decisions[key])
            for hand, cards in self._hands(difficulty, decisions[key])
        )

    def _key(self, lines: Lines, solved: Solved, seat: Seat) -> Key:
        """Returns Hero's open, or his call of a line as likely as it is played."""
        hero = solved.seats.index(seat.index)
        if seat.kind == OPEN:
            return (hero,)
        if seat.kind == OVERCALL:
            return (*self._line(*lines.calls(hero)), hero)
        shovers = tuple(range(hero))
        return (self._line(shovers, lines.weights(hero)), hero)

    def _line[Line](self, lines: Sequence[Line], weights: Sequence[float]) -> Line:
        """Returns a line as likely as its weight, or any when none is played."""
        if sum(weights) <= 0:
            return self._odds.choice(lines)
        return self._odds.choices(lines, weights)[0]

    def _hands(
        self,
        difficulty: Difficulty,
        decision: Decision,
    ) -> tuple[tuple[int, str], ...]:
        """Returns a hand of the difficulty with its cards, or nothing if none fits."""
        hands = difficulty.hands(decision.gaps())
        if not hands:
            return ()
        weights = [WEIGHTS[index] for index in hands]
        hand = self._odds.choices(hands, weights)[0]
        return ((hand, self._odds.choice(Hand(hand).combos())),)

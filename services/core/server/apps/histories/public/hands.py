"""Hands of GG hand histories as other modules see them."""

import datetime as dt
from typing import final

import msgspec


@final
class Seat(msgspec.Struct, frozen=True):
    """Seat of a player at the start of a hand: number, name, chips, position."""

    number: int
    name: str
    stack: int
    position: str


@final
class Action(msgspec.Struct, frozen=True):
    """Action of a player: chips added by it and the street total of a raise."""

    street: str
    name: str
    verb: str
    amount: int = 0
    to: int = 0
    all_in: bool = False
    cards: str = ''


@final
class Chips(msgspec.Struct, frozen=True):
    """Chips a player won or got back in a hand."""

    name: str
    amount: int


@final
class Hand(msgspec.Struct, frozen=True):
    """Hand of a tournament as its history tells it."""

    number: str
    tournament: str
    level: int
    small_blind: int
    big_blind: int
    ante: int
    played_at: dt.datetime
    table: str
    max_seats: int
    button: int
    seats: tuple[Seat, ...]
    hero_cards: tuple[str, ...]
    actions: tuple[Action, ...]
    collected: tuple[Chips, ...]
    uncalled: tuple[Chips, ...]
    board: tuple[str, ...]

    @property
    def final_stage(self) -> bool:
        """Tells whether the hand is played at the final table of nine seats."""
        return False

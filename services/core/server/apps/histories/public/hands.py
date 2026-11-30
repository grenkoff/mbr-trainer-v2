"""Hands of GG hand histories as other modules see them."""

import datetime as dt
from typing import final

import msgspec


@final
class Seat(msgspec.Struct, frozen=True):
    """Player at the start of a hand: name, chips and position."""

    name: str
    stack: int
    position: str


@final
class Action(msgspec.Struct, frozen=True):
    """Action of a player on a street with the chips it adds, the total of a raise."""

    name: str
    verb: str
    amount: int = 0
    street: str = 'PRE'
    to: int = 0
    all_in: bool = False


@final
class Shown(msgspec.Struct, frozen=True):
    """Cards a player showed at the showdown."""

    name: str
    cards: tuple[str, ...]


@final
class Chips(msgspec.Struct, frozen=True):
    """Chips a player collected from a pot or got back uncalled."""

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
    final_stage: bool
    seats: tuple[Seat, ...]
    actions: tuple[Action, ...]
    cards: tuple[str, ...] = ()
    board: tuple[str, ...] = ()
    shown: tuple[Shown, ...] = ()
    collected: tuple[Chips, ...] = ()
    returned: tuple[Chips, ...] = ()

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
    """Action of a player with the chips it adds."""

    name: str
    verb: str
    amount: int = 0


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
    hero_cards: tuple[str, ...]
    actions: tuple[Action, ...]

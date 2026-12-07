"""Spots of push/fold kept in the tables of statistics, and the hands to chart."""

from decimal import Decimal
from types import MappingProxyType
from typing import Final, final

import attrs
import msgspec
from django.db import transaction
from django.db.models import Aggregate, Q, QuerySet, Sum
from django.db.models import Count as Counted

from server.apps.histories.public.events import HistoriesImported
from server.apps.histories.public.hands import Hand
from server.apps.histories.public.tournaments import Tournaments
from server.apps.statistics import models
from server.apps.statistics.infra.tables import cards, table
from server.apps.statistics.logic.charting import Deal, Spot
from server.apps.statistics.logic.decisions import FOLD, OTHER, PLAY
from server.apps.statistics.logic.leaks import Count, Sift, Tally
from server.apps.statistics.logic.stages import POSITIONS, bucket
from server.common.outbox.relay import Envelope

_COLUMNS: Final = MappingProxyType({
    'stage': 'final',
    'buyin': 'buyin',
    'players': 'players',
    'position': 'position',
    'leader': 'leader',
    'kind': 'kind',
    'versus': 'versus',
    'stack': 'stack',
})
_FIELDS: Final = tuple(field.name for field in attrs.fields(Spot))
_WORST: Final = 400
_ID: Final = 'id'
_LOSS: Final = 'loss'


@final
@attrs.define(slots=True, frozen=True)
class StoredCharts:
    """Tournaments waiting to be charted, and the spots kept, summed up in SQL."""

    def stale(self) -> tuple[str, ...]:
        """Returns the first tournament waiting to be charted, if any."""
        waiting = models.Chart.objects.filter(stale=True).order_by(_ID)
        return tuple(waiting.values_list('tournament', flat=True)[:1])

    def keep(self, tournament: str, spots: tuple[Spot, ...]) -> None:
        """Keeps the spots of a tournament in place of the old ones, no longer waiting."""
        with transaction.atomic():
            models.Spot.objects.filter(tournament=tournament).delete()
            models.Spot.objects.bulk_create(
                models.Spot(**attrs.asdict(spot), stack=bucket(spot.depth))
                for spot in spots
            )
            models.Chart.objects.update_or_create(
                tournament=tournament,
                defaults={'stale': False},
            )

    def counts(self, sift: Sift, fields: tuple[str, ...]) -> tuple[Count, ...]:
        """Returns the tallies of Hero and of the opponents by the fields given."""
        columns = [_COLUMNS[field] for field in fields]
        rows = _sifted(sift).values('hero', *columns).annotate(**_sums()).order_by()
        return tuple(
            Count(
                hero=row['hero'],
                key=tuple(str(row[column]) for column in columns),
                tally=Tally(
                    decisions=row['decisions'],
                    plays=row['plays'],
                    share=row['share'],
                    others=row['others'],
                    judged=row['judged'],
                    mistakes=row['mistakes'],
                    tight=row['tight'],
                    loose=row['loose'],
                ),
            )
            for row in rows
        )

    def worst(self, sift: Sift) -> tuple[Spot, ...]:
        """Returns Hero's costliest spots, the costliest first."""
        costly = _sifted(sift).filter(hero=True, loss__gt=0).order_by('-loss', _ID)
        return tuple(Spot(**row) for row in costly.values(*_FIELDS)[:_WORST])

    def waiting(self) -> int:
        """Returns how many tournaments wait to be charted."""
        return models.Chart.objects.filter(stale=True).count()

    def buyins(self) -> tuple[Decimal, ...]:
        """Returns every buy-in charted, the cheapest first."""
        buyins = models.Spot.objects.order_by('buyin').values_list('buyin', flat=True)
        return tuple(buyins.distinct())


@final
@attrs.define(slots=True, frozen=True)
class StaleCharts:
    """Observer: the tournaments of every upload wait to be charted again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the tournaments of the fact as waiting."""
        fact = msgspec.convert(envelope.payload, HistoriesImported)
        with transaction.atomic():
            for tournament in fact.tournaments:
                models.Chart.objects.update_or_create(
                    tournament=tournament,
                    defaults={'stale': True},
                )


@final
@attrs.define(slots=True, frozen=True)
class HistoryCharts:
    """Adapter: the hands of a tournament of histories as the leaks chart them."""

    _kept: Tournaments

    def dealt(self, tournament: str) -> tuple[Deal, ...]:
        """Returns the hands of a tournament with every position known."""
        return tuple(
            _deal(hand)
            for played in self._kept.tournament(tournament)
            for hand in played.hands
            if _seated(hand)
        )


def _sifted(sift: Sift) -> QuerySet[models.Spot]:
    """Returns the spots the sift keeps."""
    wanted = {
        'final__in': sift.final,
        'buyin__in': sift.buyin,
        'players__in': sift.players,
        'stack__in': sift.stack,
    }
    return models.Spot.objects.filter(**{
        name: values for name, values in wanted.items() if values
    })


def _sums() -> dict[str, Aggregate]:
    """Returns the sums of a tally in SQL."""
    answered = Q(answer__in=(PLAY, FOLD))
    return {
        'decisions': Counted(_ID, filter=answered),
        'plays': Counted(_ID, filter=Q(answer=PLAY)),
        'share': Sum('share', filter=answered, default=0),
        'others': Counted(_ID, filter=Q(answer=OTHER)),
        'judged': Counted(_ID, filter=answered & ~Q(best='')),
        'mistakes': Counted(_ID, filter=Q(loss__gt=0)),
        'tight': Sum(_LOSS, filter=Q(answer=FOLD), default=0),
        'loose': Sum(_LOSS, filter=Q(answer=PLAY), default=0),
    }


def _seated(hand: Hand) -> bool:
    """Tells whether the players of a hand sit in the positions of its size."""
    positions = {seat.position for seat in hand.seats}
    return positions == set(POSITIONS[-len(hand.seats) :])


def _deal(hand: Hand) -> Deal:
    """Returns a hand of histories as the leaks chart it."""
    return Deal(
        tournament=hand.tournament,
        final=hand.final_stage,
        buyin=hand.buyin,
        small_blind=hand.small_blind,
        ante=hand.ante,
        table=table(hand, ''),
        cards=tuple((seat.name, cards(hand, seat.name)) for seat in hand.seats),
    )

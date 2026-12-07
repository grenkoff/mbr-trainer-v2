"""Spots of push/fold kept in the tables of statistics, summed up in SQL."""

from decimal import Decimal
from types import MappingProxyType
from typing import Final, final

import attrs
from django.db import models as db
from django.db import transaction

from server.apps.statistics import models
from server.apps.statistics.logic.charting import Spot
from server.apps.statistics.logic.decisions import FOLD, OTHER, PLAY
from server.apps.statistics.logic.leaks import Count, Sift, Tally
from server.apps.statistics.logic.stages import bucket

_BUYIN: Final = 'buyin'
_COLUMNS: Final = MappingProxyType({
    'stage': 'final',
    _BUYIN: _BUYIN,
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
        """Keeps the spots of a tournament in place of the old ones, done."""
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
        grouped = _sifted(sift).values('hero', *columns)
        rows = grouped.annotate(**_sums()).order_by()
        return tuple(
            Count(
                hero=row['hero'],
                key=tuple(str(row[column]) for column in columns),
                tally=_tally(row),
            )
            for row in rows
        )

    def worst(self, sift: Sift) -> tuple[Spot, ...]:
        """Returns Hero's costliest spots, the costliest first."""
        costly = _sifted(sift).filter(hero=True, loss__gt=0)
        rows = costly.order_by('-loss', _ID).values(*_FIELDS)
        return tuple(Spot(**row) for row in rows[:_WORST])

    def waiting(self) -> int:
        """Returns how many tournaments wait to be charted."""
        return models.Chart.objects.filter(stale=True).count()

    def buyins(self) -> tuple[Decimal, ...]:
        """Returns every buy-in charted, the cheapest first."""
        buyins = models.Spot.objects.order_by(_BUYIN).values_list(_BUYIN, flat=True)
        return tuple(buyins.distinct())


def _sifted(sift: Sift) -> db.QuerySet[models.Spot]:
    """Returns the spots the sift keeps."""
    wanted = {
        'final__in': sift.final,
        'buyin__in': sift.buyin,
        'players__in': sift.players,
        'stack__in': sift.stack,
    }
    return models.Spot.objects.filter(**{
        name: chosen for name, chosen in wanted.items() if chosen
    })


def _sums() -> dict[str, db.Aggregate]:
    """Returns the sums of a tally in SQL."""
    answered = db.Q(answer__in=(PLAY, FOLD))
    return {
        'decisions': db.Count(_ID, filter=answered),
        'plays': db.Count(_ID, filter=db.Q(answer=PLAY)),
        'share': db.Sum('share', filter=answered, default=0),
        'others': db.Count(_ID, filter=db.Q(answer=OTHER)),
        'judged': db.Count(_ID, filter=answered & ~db.Q(best='')),
        'mistakes': db.Count(_ID, filter=db.Q(loss__gt=0)),
        'tight': db.Sum(_LOSS, filter=db.Q(answer=FOLD), default=0),
        'loose': db.Sum(_LOSS, filter=db.Q(answer=PLAY), default=0),
    }


def _tally(row: dict[str, float]) -> Tally:
    """Returns the tally of a row of sums."""
    return Tally(
        decisions=int(row['decisions']),
        plays=int(row['plays']),
        share=row['share'],
        others=int(row['others']),
        judged=int(row['judged']),
        mistakes=int(row['mistakes']),
        tight=row['tight'],
        loose=row['loose'],
    )

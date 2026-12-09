"""Tournaments summed up for the pages of the statistics, kept in its tables."""

from collections import Counter
from typing import Final, final

import attrs
import msgspec
from django.db import models as db
from django.db import transaction

from server.apps.histories.public.events import HistoriesImported
from server.apps.library.public.events import SetupSolved
from server.apps.statistics import models
from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.scouting import Digest, Scouted, Waiting
from server.common.outbox.relay import Envelope

_ID: Final = 'id'
_LAYOUT: Final = 2


def _counted(kind: type, raw: dict[object, int]) -> Counter[object]:
    """Returns counts read back as a counter, the only type msgpack lacks."""
    return Counter(raw)


_SCOUTED: Final = msgspec.msgpack.Decoder(tuple[Scouted, ...], dec_hook=_counted)
_DECIDED: Final = msgspec.msgpack.Decoder(tuple[Scored, ...])


@final
@attrs.define(slots=True, frozen=True)
class StoredDigests:
    """Tournaments waiting to be summed up, and the sums kept of every tournament."""

    def stale(self) -> tuple[Waiting, ...]:
        """Returns the first tournament waiting or kept in an older layout, if any."""
        waiting = models.Digest.objects.filter(
            db.Q(stale=True) | db.Q(layout__lt=_LAYOUT),
        ).order_by(_ID)
        rows = waiting.values('tournament', 'version')[:1]
        return tuple(Waiting(**row) for row in rows)

    def keep(self, waiting: Waiting, digest: Digest) -> None:
        """Keeps the sums of a tournament, done unless it was marked meanwhile."""
        kept = models.Digest.objects.filter(tournament=waiting.tournament)
        with transaction.atomic():
            kept.update(
                scouted=msgspec.msgpack.encode(digest.scouted),
                decisions=msgspec.msgpack.encode(digest.decisions),
                layout=_LAYOUT,
            )
            kept.filter(version=waiting.version).update(stale=False)

    def scouted(self) -> tuple[Scouted, ...]:
        """Returns the opponents of every tournament summed up."""
        kept = _kept('scouted')
        return tuple(one for packed in kept for one in _SCOUTED.decode(packed))

    def scored(self) -> tuple[Scored, ...]:
        """Returns Hero's decisions of every tournament summed up."""
        kept = _kept('decisions')
        return tuple(one for packed in kept for one in _DECIDED.decode(packed))


@final
@attrs.define(slots=True, frozen=True)
class StaleDigests:
    """Observer: the tournaments of every upload wait to be summed up again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the tournaments of the fact as waiting."""
        fact = msgspec.convert(envelope.payload, HistoriesImported)
        _marked(fact.tournaments)


def _kept(column: str) -> list[bytes]:
    """Returns the sums kept in a column for every tournament summed up."""
    kept = models.Digest.objects.filter(**{f'{column}__isnull': False})
    return list(kept.order_by(_ID).values_list(column, flat=True))


def _marked(tournaments: tuple[str, ...]) -> None:
    """Marks the tournaments as waiting to be summed up again."""
    digests = models.Digest.objects
    with transaction.atomic():
        for tournament in tournaments:
            kept = digests.filter(tournament=tournament)
            if not kept.update(stale=True, version=db.F('version') + 1):
                digests.create(tournament=tournament)


@final
@attrs.define(slots=True, frozen=True)
class SolvedDigests:
    """Observer: the tournament of every hand solved waits to be summed up again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the tournament of the hand solved as waiting."""
        fact = msgspec.convert(envelope.payload, SetupSolved)
        _marked((fact.tournament,))

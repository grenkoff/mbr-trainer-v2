"""Tournaments read through the facade of histories."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Played
from server.apps.histories.public.tournaments import Tournaments as Kept
from server.apps.statistics.infra.tables import seen
from server.apps.statistics.logic.preflop import HERO
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.scouting import Scouting
from server.apps.statistics.logic.tournaments import Tournament


@final
@attrs.define(slots=True, frozen=True)
class HistoriesTournaments:
    """Adapter: the tournaments of histories with the hands seen and the finishes."""

    _kept: Kept

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament that has hands, with the hands Hero was seen in."""
        return tuple(map(_tournament, filter(_dealt, self._kept.played())))


@final
@attrs.define(slots=True, frozen=True)
class ScoutedTournaments:
    """Adapter: the tournaments of the statistics read from the sums kept of each."""

    _scouting: Scouting

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament summed up, with Hero's preflop and finishes."""
        return tuple(
            Tournament(
                started=one.started,
                buyin=one.buyin,
                finish=one.finish,
                seen=one.mine,
                number=one.number,
            )
            for one in self._scouting.scouted()
        )


def _dealt(played: Played) -> bool:
    """Tells whether a tournament has hands."""
    return bool(played.hands)


def _tournament(played: Played) -> Tournament:
    """Returns a tournament of histories as the statistics read it, Hero's hands."""
    started = played.hands[0].played_at
    final = any(hand.final_stage for hand in played.hands)
    return Tournament(
        number=played.tournament,
        started=started,
        buyin=tuple(summary.buyin for summary in played.summary),
        finish=tuple(
            Finish(
                tournament=played.tournament,
                started=started,
                buyin=summary.buyin,
                place=summary.place,
                received=summary.received,
                final=final,
            )
            for summary in played.summary
        ),
        seen=seen(played.hands, lambda name: name == HERO),
    )

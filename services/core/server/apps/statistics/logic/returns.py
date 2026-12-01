"""Returns of the tournaments told without the luck of bounties and all-ins."""

import statistics
from collections.abc import Iterable, Sequence
from itertools import accumulate
from operator import attrgetter
from typing import Final, final

import attrs

from server.apps.statistics.logic.results import spread
from server.apps.statistics.logic.swings import Swings
from server.apps.statistics.logic.tournaments import Tournament
from server.apps.statistics.logic.yields import Curve, Curves, Finals, Returns

_BOUNTY: Final = 0.945
_CHIPS: Final = 1000
_CHIP: Final = 0.00092


@final
@attrs.define(slots=True, frozen=True)
class Yield:
    """Tournaments filtered, whose returns are told without luck."""

    _tournaments: Sequence[Tournament]

    def returns(self) -> Returns:
        """Returns the mean return with mean bounties, all-ins at EV, without luck."""
        summed = [one.swings for one in self._tournaments if one.finish]
        return Returns(
            mean=spread([_mean(swings) for swings in summed]),
            expected=spread([_expected(swings) for swings in summed]),
            luckless=spread([_luckless(swings) for swings in summed]),
        )

    def curves(self) -> Curves:
        """Returns the money won so far four ways and the Rush chips two ways."""
        summed = [one for one in self._tournaments if one.finish]
        played = sorted(summed, key=attrgetter('started'))
        money = [_ways(one) for one in played]
        rush = [(one.swings.rush, one.swings.rush_ev) for one in played]
        return Curves(_running(money), _running(rush))

    def finals(self) -> Finals:
        """Returns the mean money at the start of a final table and the luck there."""
        reached = [
            one.swings
            for one in self._tournaments
            if any(seen.final for seen in one.seen)
        ]
        return Finals(
            start=_average([swings.start for swings in reached]),
            luck_mine=_average([swings.luck_mine for swings in reached]),
            luck_others=_average([swings.luck_others for swings in reached]),
        )


def _ways(tournament: Tournament) -> tuple[float, ...]:
    """Returns the return as it was, with mean bounties, all-ins at EV, no luck."""
    swings = tournament.swings
    actual = sum(finish.roi() for finish in tournament.finish)
    return (actual, _mean(swings), _expected(swings), _luckless(swings))


def _running(rows: Iterable[Sequence[float]]) -> tuple[Curve, ...]:
    """Returns each column of the rows summed so far, from zero."""
    columns = zip(*rows, strict=True)
    return tuple(tuple(accumulate(column, initial=0)) for column in columns)


def _mean(swings: Swings) -> float:
    """Returns the return of a tournament with every bounty at the mean."""
    bounties = swings.knockouts_rush * _BOUNTY
    return swings.start + swings.final + bounties - 1


def _expected(swings: Swings) -> float:
    """Returns the return with mean bounties and the all-ins at their expectation."""
    bounties = swings.knockouts_rush_ev * _BOUNTY
    return swings.start + swings.final_ev + bounties - 1


def _luckless(swings: Swings) -> float:
    """Returns the return with the Rush chips at their mean worth too."""
    chips = (_CHIPS + swings.rush_ev) * _CHIP
    bounties = swings.knockouts_rush_ev * _BOUNTY
    return chips + swings.final_ev + bounties - 1


def _average(numbers: Sequence[float]) -> float:
    """Returns the mean of numbers, or zero without any."""
    return statistics.fmean(numbers) if numbers else 0

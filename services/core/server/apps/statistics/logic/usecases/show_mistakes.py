"""Use cases that list Hero's mistakes against HRC and show one of them."""

from typing import final

import attrs

from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.mistakes import Decisions, Listing, Query, Sheet
from server.apps.statistics.logic.verdicts import Verdicts


@final
@attrs.define(slots=True, frozen=True)
class ShowMistakes:
    """Lists the decisions of a query, a page at a time."""

    _decisions: Decisions

    def __call__(self, query: Query) -> Sheet:
        """Returns the page of the query of the decisions it keeps, in its order."""
        scored = self._decisions.scored()
        every = attrs.evolve(query, every=True)
        summed = Verdicts([one for one in scored if every.keeps(one)])
        kept = [one for one in scored if query.keeps(one)]
        return Listing(query.ordered(kept), summed).sheet(query.page)


@final
@attrs.define(slots=True, frozen=True)
class ShowMistake:
    """Shows Hero's decision in one hand."""

    _decisions: Decisions

    def __call__(self, hand: str) -> tuple[Scored, ...]:
        """Returns the decision of the hand, or nothing when it has none."""
        return tuple(one for one in self._decisions.scored() if one.hand == hand)

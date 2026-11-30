"""Form of the hands shown that the page of the opponents puts on the grid."""

from typing import Final, final

from django import forms

from server.apps.statistics.logic.mistakes import ANY
from server.apps.statistics.logic.showing import Sight
from server.apps.statistics.logic.stages import BUCKETS

_PICK: Final = forms.Select(attrs={'class': 'ds-input'})
_RUSH: Final = 'rush'
_CALL: Final = 'call'
_STAGES: Final = (('final', 'Финальный стол'), (_RUSH, 'Rush'))
_KINDS: Final = ((_CALL, 'Колл пуша'), ('shove', 'Опен-пуш'))
_DEPTHS: Final = ((ANY, 'Любой'), *zip(BUCKETS, BUCKETS, strict=True))
_CALLS: Final = Sight(final=True, kind=_CALL)


@final
class SightForm(forms.Form):
    """Which hands shown to put on the grid: stage, kind and stack."""

    stage = forms.ChoiceField(
        label='Стадия',
        required=False,
        choices=_STAGES,
        widget=_PICK,
    )
    kind = forms.ChoiceField(
        label='Показанные руки',
        required=False,
        choices=_KINDS,
        widget=_PICK,
    )
    depth = forms.ChoiceField(
        label='Стек',
        required=False,
        choices=_DEPTHS,
        widget=_PICK,
    )

    def sight(self) -> Sight:
        """Returns the sight of a valid form, or the calls of the final table."""
        if not self.is_valid():
            return _CALLS
        cleaned = self.cleaned_data
        return Sight(
            final=cleaned['stage'] != _RUSH,
            kind=cleaned['kind'] or _CALL,
            depth=cleaned['depth'] or ANY,
        )
